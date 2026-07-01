#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BLENDER="${BLENDER_EXECUTABLE:-/home/juan/blender-5.1.2/blender}"
BLEND="${BLENDER_MCP_BLEND:-/home/juan/Documents/BlenderSaves/summit/riflemenExport.blend}"
export BLENDER_MCP_CONFIG="${BLENDER_MCP_CONFIG:-$ROOT/config.json}"

if curl -sf --connect-timeout 1 "http://127.0.0.1:9876/health" >/dev/null 2>&1; then
  echo "Bridge already up: http://127.0.0.1:9876/health"
  exit 0
fi

echo "Starting Blender MCP bridge..."
echo "  Blender: $BLENDER"
echo "  Blend:   $BLEND"

nohup "$BLENDER" "$BLEND" --python "$ROOT/scripts/start_bridge_daemon.py" \
  >> "$ROOT/bridge.log" 2>&1 &

echo "Waiting for bridge..."
for _ in $(seq 1 30); do
  if curl -sf --connect-timeout 1 "http://127.0.0.1:9876/health" >/dev/null 2>&1; then
    echo "Bridge is up: http://127.0.0.1:9876/health"
    exit 0
  fi
  sleep 1
done

echo "Bridge did not start in time. Check $ROOT/bridge.log" >&2
tail -20 "$ROOT/bridge.log" >&2 || true
exit 1
