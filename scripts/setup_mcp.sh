#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ ! -d .venv ]]; then
  python3 -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate
pip install -q -e .

echo "MCP server installed. Test with Blender bridge running:"
echo "  curl -s http://127.0.0.1:9876/health"
echo ""
echo "Add to ~/.cursor/mcp.json (see README.md)"
