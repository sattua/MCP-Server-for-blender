#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ADDON_SRC="$ROOT/blender_addon/blender_mcp_bridge"
ADDON_NAME="blender_mcp_bridge"

if [[ ! -d "$ADDON_SRC" ]]; then
  echo "Addon source not found: $ADDON_SRC" >&2
  exit 1
fi

BLENDER_VERSION="${BLENDER_VERSION:-4.2}"
ADDON_DEST="$HOME/.config/blender/${BLENDER_VERSION}/scripts/addons/${ADDON_NAME}"

mkdir -p "$(dirname "$ADDON_DEST")"
rm -rf "$ADDON_DEST"
cp -r "$ADDON_SRC" "$ADDON_DEST"

echo "Installed addon to: $ADDON_DEST"
echo ""
echo "Next steps:"
echo "  1. Open Blender ${BLENDER_VERSION}+"
echo "  2. Edit > Preferences > Add-ons > search 'MCP Bridge' > Enable"
echo "  3. View3D sidebar (N) > tab MCP > Start Server"
echo ""
echo "Optional: copy config"
echo "  cp $ROOT/config.example.json $ROOT/config.json"
