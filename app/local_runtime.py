"""Discover installed local tool paths before runtime startup."""

from __future__ import annotations

import os
from pathlib import Path


def configure_local_tools() -> None:
    """Find user-installed tools before capability checks or MCP subprocesses run."""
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
    candidates = [home / ".pdtm/go/bin", home / "go/bin", home / ".local/bin"]
    if java_home := os.environ.get("JAVA_HOME"):
        candidates.insert(0, Path(java_home) / "bin")
    paths = [str(p) for p in candidates if p.is_dir()]
    paths.extend(os.environ.get("PATH", "").split(os.pathsep))
    os.environ["PATH"] = os.pathsep.join(dict.fromkeys(p for p in paths if p))
