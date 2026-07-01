from __future__ import annotations

from typing import Any, Callable

CommandHandler = Callable[..., dict[str, Any]]

_REGISTRY: dict[str, CommandHandler] = {}


def register_command(name: str) -> Callable[[CommandHandler], CommandHandler]:
    def decorator(func: CommandHandler) -> CommandHandler:
        _REGISTRY[name] = func
        return func

    return decorator


def get_command(name: str) -> CommandHandler | None:
    return _REGISTRY.get(name)


def list_commands() -> list[str]:
    return sorted(_REGISTRY.keys())


def dispatch(name: str, args: dict[str, Any]) -> dict[str, Any]:
    handler = get_command(name)
    if handler is None:
        return {
            "ok": False,
            "error": f"Unknown command: {name}",
            "hints": list_commands(),
        }

    try:
        data = handler(**args)
        return {"ok": True, "data": data}
    except Exception as exc:  # noqa: BLE001 — return errors to MCP agent
        return {"ok": False, "error": str(exc), "hints": []}
