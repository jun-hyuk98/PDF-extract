"""Helpers for routing workflow logs to the UI."""

from __future__ import annotations

from collections.abc import Callable


LogHandler = Callable[[str], None]


def emit(log_handler: LogHandler | None, message: str) -> None:
    """Send a message to the active log handler if one is configured."""
    if log_handler is not None:
        log_handler(message)

