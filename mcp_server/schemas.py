from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


class BridgeConfig(BaseModel):
    blender_executable: str = "/usr/bin/blender"
    bridge_host: str = "127.0.0.1"
    bridge_port: int = 9876
    export_targets: dict[str, str] = Field(default_factory=dict)
    summit_conventions: dict[str, Any] = Field(default_factory=dict)

    @property
    def bridge_url(self) -> str:
        return f"http://{self.bridge_host}:{self.bridge_port}"


def load_config() -> BridgeConfig:
    config_path = os.environ.get("BLENDER_MCP_CONFIG")
    if config_path and Path(config_path).is_file():
        data = json.loads(Path(config_path).read_text(encoding="utf-8"))
        return BridgeConfig.model_validate(data)

    default_path = Path(__file__).resolve().parent.parent / "config.json"
    if default_path.is_file():
        data = json.loads(default_path.read_text(encoding="utf-8"))
        return BridgeConfig.model_validate(data)

    example_path = Path(__file__).resolve().parent.parent / "config.example.json"
    if example_path.is_file():
        data = json.loads(example_path.read_text(encoding="utf-8"))
        return BridgeConfig.model_validate(data)

    return BridgeConfig()


class ExecuteRequest(BaseModel):
    command: str
    args: dict[str, Any] = Field(default_factory=dict)


class ExecuteResponse(BaseModel):
    ok: bool
    data: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None
    hints: list[str] = Field(default_factory=list)
