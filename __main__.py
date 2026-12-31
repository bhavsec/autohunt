"""AutoHunt process entrypoint."""

from __future__ import annotations


def run(argv: list[str] | None = None) -> None:
    import os

    os.environ.setdefault("AUTOHUNT_LOCAL", "1")
    if os.environ.get("STY"):
        os.environ.pop("NO_COLOR", None)
        os.environ.pop("COLORTERM", None)
        os.environ["TEXTUAL_COLOR_SYSTEM"] = "256"
    from autohunt.app.cli import run as app_run

    app_run(argv)


if __name__ == "__main__":
    run()
