from __future__ import annotations

import json
import queue
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import urlparse

from blender_mcp_bridge.commands._load import *  # noqa: F403
from blender_mcp_bridge.commands.registry import dispatch

_pending: queue.Queue[dict[str, Any]] = queue.Queue()
_timer_registered = False


def _process_queue() -> float | None:
    global _timer_registered
    try:
        job = _pending.get_nowait()
    except queue.Empty:
        _timer_registered = False
        return None

    job["result"] = dispatch(job["command"], job["args"])
    job["event"].set()

    if not _pending.empty():
        return 0.01

    _timer_registered = False
    return None


def _schedule_process() -> None:
    global _timer_registered
    import bpy

    if _timer_registered:
        return
    _timer_registered = True
    bpy.app.timers.register(_process_queue, first_interval=0.01)


class _BridgeHandler(BaseHTTPRequestHandler):
    server_version = "BlenderMCPBridge/0.1"

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A003
        print(f"[BlenderMCPBridge] {self.address_string()} - {format % args}")

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path == "/health":
            self._send_json(200, {"ok": True, "status": "running"})
            return
        self._send_json(404, {"ok": False, "error": "Not found"})

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path != "/execute":
            self._send_json(404, {"ok": False, "error": "Not found"})
            return

        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        try:
            payload = json.loads(raw.decode("utf-8"))
            command = payload["command"]
            args = payload.get("args", {})
        except (json.JSONDecodeError, KeyError) as exc:
            self._send_json(400, {"ok": False, "error": f"Invalid JSON payload: {exc}"})
            return

        job: dict[str, Any] = {
            "command": command,
            "args": args,
            "event": threading.Event(),
            "result": None,
        }
        _pending.put(job)
        _schedule_process()

        if not job["event"].wait(timeout=120.0):
            self._send_json(
                504,
                {"ok": False, "error": "Command timed out waiting for Blender main thread"},
            )
            return

        self._send_json(200, job["result"])


_server: ThreadingHTTPServer | None = None
_server_thread: threading.Thread | None = None


def start_server(host: str = "127.0.0.1", port: int = 9876) -> None:
    global _server, _server_thread
    if _server is not None:
        raise RuntimeError("Bridge server already running")

    _server = ThreadingHTTPServer((host, port), _BridgeHandler)
    _server_thread = threading.Thread(target=_server.serve_forever, daemon=True)
    _server_thread.start()
    print(f"[BlenderMCPBridge] Listening on http://{host}:{port}")


def stop_server() -> None:
    global _server, _server_thread
    if _server is None:
        return
    _server.shutdown()
    _server.server_close()
    _server = None
    _server_thread = None
    print("[BlenderMCPBridge] Server stopped")


def is_running() -> bool:
    return _server is not None
