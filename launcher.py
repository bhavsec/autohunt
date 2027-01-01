"""AutoHunt command entrypoints with a shared Screen session for interactive use."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager


def screen_executable() -> str:
    """Find Screen with SGR mouse support, including outside Homebrew's PATH."""
    candidates = dict.fromkeys(
        candidate
        for candidate in (
            shutil.which("screen"),
            "/opt/homebrew/opt/screen/bin/screen",
            "/usr/local/opt/screen/bin/screen",
        )
        if candidate
    )
    for candidate in candidates:
        try:
            result = subprocess.run(
                [candidate, "--version"],
                capture_output=True,
                text=True,
                errors="replace",
                timeout=3,
            )
        except (OSError, subprocess.SubprocessError):
            continue
        match = re.search(r"Screen version (\d+)\.(\d+)(?:\.(\d+))?", result.stdout)
        if match and tuple(int(part or "0") for part in match.groups()) >= (4, 7, 0):
            return candidate
    raise SystemExit(
        "AutoHunt requires GNU Screen 4.7 or newer for UTF-8 mouse input. "
        "On macOS, install it with: brew install screen"
    )


def _reset_mouse_tracking() -> None:
    """Clear reporting left behind by a failed input thread before attaching."""
    if sys.stdout.isatty():
        sys.stdout.write(
            "".join(f"\x1b[?{mode}l" for mode in (1000, 1002, 1003, 1005, 1006, 1015, 1016))
        )
        sys.stdout.flush()


@contextmanager
def _terminal_without_flow_control() -> Iterator[None]:
    """Pass Ctrl+Q to Screen, restoring the caller's terminal on return."""
    if os.name != "posix" or not sys.stdin.isatty():
        yield
        return

    import termios

    try:
        descriptor = sys.stdin.fileno()
        original = termios.tcgetattr(descriptor)
        current = original.copy()
        current[0] &= ~(termios.IXON | termios.IXOFF)
        termios.tcsetattr(descriptor, termios.TCSANOW, current)
    except (OSError, ValueError, termios.error):
        yield
        return
    try:
        yield
    finally:
        try:
            termios.tcsetattr(descriptor, termios.TCSANOW, original)
        except (OSError, ValueError, termios.error):
            pass  # The SSH terminal may already have closed.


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
    if is_cli_invocation(args):
        from autohunt.__main__ import run as cli_run

        cli_run(args)
        return
    screen = screen_executable()
    _reset_mouse_tracking()
    command = [
        screen,
        "-U",
        "-fn",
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
    with _terminal_without_flow_control():
        return_code = subprocess.call(command, env=dict(os.environ))
    raise SystemExit(return_code)


if __name__ == "__main__":
    run()
