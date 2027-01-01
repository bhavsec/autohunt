"""Discover installed local tool paths before runtime startup."""

from __future__ import annotations

import os
import sys
from pathlib import Path


def configure_local_tools() -> None:
    """Find user-installed tools before capability checks or MCP subprocesses run."""
    from autohunt.app.local_credentials import load_local_integration_environment

    load_local_integration_environment()
    home = Path.home()
    tools = home / ".local/share/autohunt/tools"
    java = tools / "java"
    if (java / "bin/java").is_file():
        os.environ.setdefault("JAVA_HOME", str(java))
    for ghidra in (
        tools / "ghidra-home",
        Path("/usr/local/opt/ghidra/libexec"),
        Path("/opt/homebrew/opt/ghidra/libexec"),
    ):
        if (ghidra / "ghidraRun").is_file():
            os.environ.setdefault("GHIDRA_INSTALL_DIR", str(ghidra))
            break
    candidates = [home / ".pdtm/go/bin", home / "go/bin"]
    if sys.prefix != sys.base_prefix:
        candidates.append(Path(sys.executable).parent)
    candidates.append(home / ".local/bin")
    if java_home := os.environ.get("JAVA_HOME"):
        candidates.insert(0, Path(java_home) / "bin")
    paths = [str(p) for p in candidates if p.is_dir()]
    paths.extend(os.environ.get("PATH", "").split(os.pathsep))
    paths.extend(
        str(path)
        for path in (
            Path("/opt/homebrew/bin"),
            Path("/opt/homebrew/sbin"),
            Path("/usr/local/bin"),
            Path("/usr/local/sbin"),
            Path("/Applications/Docker.app/Contents/Resources/bin"),
        )
        if path.is_dir()
    )
    os.environ["PATH"] = os.pathsep.join(dict.fromkeys(p for p in paths if p))
