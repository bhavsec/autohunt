"""Entry points for the AutoHunt SDK app package."""

from __future__ import annotations

import typing as t

__all__ = ["DEFAULT_INSTANCE", "AutoHunt"]


def __getattr__(name: str) -> t.Any:
    if name not in __all__:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

    from autohunt.app.main import DEFAULT_INSTANCE, AutoHunt

    exports = {
        "DEFAULT_INSTANCE": DEFAULT_INSTANCE,
        "AutoHunt": AutoHunt,
    }
    value = exports[name]
    globals()[name] = value
    return value
