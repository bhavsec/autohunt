"""AutoHunt command entrypoints with a shared Screen session for interactive use."""

from __future__ import annotations

import os
import subprocess
import sys


def is_cli_invocation(arguments: list[str]) -> bool:
    from autohunt.app.command_catalog import BUILTIN_COMMAND_SUMMARIES, LAZY_COMMANDS

    if any(
        arg in {"--help", "-h", "--version", "--print", "--install-completion"} for arg in arguments
    ):
        return True
    commands = set(BUILTIN_COMMAND_SUMMARIES) | set(LAZY_COMMANDS)
    commands.update(alias for _, alias, _ in LAZY_COMMANDS.values() if alias)
    return bool(arguments and arguments[0] in commands)


def run(argv: list[str] | None = None) -> None:
    args = list(sys.argv[1:] if argv is None else argv)
    os.environ.setdefault("AUTOHUNT_LOCAL", "1")
    if is_cli_invocation(args) or os.environ.get("AUTOHUNT_SCREEN_CHILD") == "1":
        from autohunt.__main__ import run as cli_run

        cli_run(args)
        return
    env = dict(os.environ, AUTOHUNT_SCREEN_CHILD="1")
    command = [
        "screen",
        "-U",
        "-T",
        "screen-256color",
        "-d",
        "-R",
        "-S",
        "autohunt",
        "-e",
        "^Gg",
        "-t",
        "autohunt",
        sys.executable,
        "-P",
        "-m",
        "autohunt",
        *args,
    ]
    raise SystemExit(subprocess.call(command, env=env))
