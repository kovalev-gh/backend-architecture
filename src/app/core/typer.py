import asyncio
import functools
from collections.abc import Callable
from typing import Any

import typer


def async_to_sync(fn: Callable[..., Any]) -> Callable[..., Any]:
    """Decorator allowing async Typer commands to run in sync mode."""
    if not asyncio.iscoroutinefunction(fn):
        return fn

    @functools.wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        coro = fn(*args, **kwargs)
        return asyncio.get_event_loop().run_until_complete(coro)

    return wrapper


typer_app = typer.Typer(help="Internal management CLI.")


@typer_app.command("noop")
@async_to_sync
async def noop() -> None:
    """A no-operation placeholder command (kept for compatibility)."""
    return None


if __name__ == "__main__":
    typer_app()
