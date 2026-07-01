from __future__ import annotations

from typing import Any

import httpx

from mcp_server.schemas import BridgeConfig, ExecuteRequest, ExecuteResponse


class BridgeError(RuntimeError):
    def __init__(self, message: str, hints: list[str] | None = None):
        super().__init__(message)
        self.hints = hints or []


class BridgeClient:
    def __init__(self, config: BridgeConfig):
        self._config = config
        self._client = httpx.Client(base_url=config.bridge_url, timeout=120.0)

    def close(self) -> None:
        self._client.close()

    def ping(self) -> dict[str, Any]:
        return self.execute("ping")

    def execute(self, command: str, **args: Any) -> dict[str, Any]:
        payload = ExecuteRequest(command=command, args=args)
        try:
            response = self._client.post("/execute", json=payload.model_dump())
        except httpx.ConnectError as exc:
            raise BridgeError(
                "Cannot connect to Blender bridge. "
                "Open Blender, enable the Blender MCP Bridge addon, and click Start Server.",
            ) from exc
        except httpx.HTTPError as exc:
            raise BridgeError(f"Bridge HTTP error: {exc}") from exc

        if response.status_code >= 400:
            raise BridgeError(f"Bridge returned HTTP {response.status_code}: {response.text}")

        parsed = ExecuteResponse.model_validate(response.json())
        if not parsed.ok:
            message = parsed.error or "Unknown bridge error"
            raise BridgeError(message, parsed.hints)

        return parsed.data
