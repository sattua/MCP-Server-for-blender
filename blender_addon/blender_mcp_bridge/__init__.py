bl_info = {
    "name": "Blender MCP Bridge",
    "author": "Summit art pipeline",
    "version": (0, 1, 0),
    "blender": (4, 0, 0),
    "location": "View3D > Sidebar > MCP",
    "description": "HTTP bridge so Cursor MCP can execute bpy commands",
    "category": "Development",
}

import bpy

from blender_mcp_bridge.config import load_bridge_config
from blender_mcp_bridge import http_server


class MCP_PT_BridgePanel(bpy.types.Panel):
    bl_label = "MCP Bridge"
    bl_idname = "MCP_PT_bridge_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "MCP"

    def draw(self, context: bpy.types.Context) -> None:
        layout = self.layout
        running = http_server.is_running()
        layout.label(text="Status: Running" if running else "Status: Stopped")
        row = layout.row()
        row.operator("mcp.start_bridge", text="Start Server")
        row.operator("mcp.stop_bridge", text="Stop Server")
        config = load_bridge_config()
        port = config.get("bridge_port", 9876)
        layout.label(text=f"Port: {port}")


class MCP_OT_StartBridge(bpy.types.Operator):
    bl_idname = "mcp.start_bridge"
    bl_label = "Start MCP Bridge"

    def execute(self, context: bpy.types.Context) -> set[str]:
        config = load_bridge_config()
        host = config.get("bridge_host", "127.0.0.1")
        port = int(config.get("bridge_port", 9876))
        try:
            http_server.start_server(host=host, port=port)
        except OSError as exc:
            self.report({"ERROR"}, f"Failed to start bridge: {exc}")
            return {"CANCELLED"}
        self.report({"INFO"}, f"MCP bridge on http://{host}:{port}")
        return {"FINISHED"}


class MCP_OT_StopBridge(bpy.types.Operator):
    bl_idname = "mcp.stop_bridge"
    bl_label = "Stop MCP Bridge"

    def execute(self, context: bpy.types.Context) -> set[str]:
        http_server.stop_server()
        self.report({"INFO"}, "MCP bridge stopped")
        return {"FINISHED"}


classes = (
    MCP_PT_BridgePanel,
    MCP_OT_StartBridge,
    MCP_OT_StopBridge,
)


def register() -> None:
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister() -> None:
    http_server.stop_server()
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
