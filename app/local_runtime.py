"""Local tool paths and prerequisites for optional service integrations."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any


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


def local_mcp_gate_reason(capability: str, server: Any) -> str | None:
    """Keep unconfigured optional services out of local startup/reconnect loops.

    A service with a required credential is enabled when that credential is
    exported. Local proxy backends are opt-in because installing their MCP
    client does not install or authenticate the backing application.
    """
    from dreadnode.app.local_model import local_mode_enabled

    if not local_mode_enabled():
        return None
    qualified = f"{capability}:{server.name}"
    requirements = {
        "attack-surface-management:shodan": ("SHODAN_API_KEY",),
        "web-security:jira": ("JIRA_BASE_URL", "JIRA_EMAIL", "JIRA_API_TOKEN"),
        "web-security:github": ("GITHUB_TOKEN",),
        "web-security:securitycontext": ("SECURITYCONTEXT_API_KEY",),
    }
    missing = [key for key in requirements.get(qualified, ()) if not os.environ.get(key)]
    if qualified == "web-security:linear" and not any(
        os.environ.get(key) for key in ("LINEAR_API_KEY", "LINEAR_ACCESS_TOKEN")
    ):
        missing = ["LINEAR_API_KEY or LINEAR_ACCESS_TOKEN"]
    if missing:
        return "Optional integration; configure " + ", ".join(missing)

    backends = {
        "web-security:caido": "CAIDO_URL",
        "web-security:caido-go": "CAIDO_URL",
        "web-security:thermoptic": "THERMOPTIC_PROXY_URL",
        "web-security:burp": "BURP_MCP_URL",
    }
    enabled = {name.strip() for name in os.environ.get("AUTOHUNT_LOCAL_SERVICES", "").split(",")}
    if qualified in backends and qualified not in enabled:
        key = backends[qualified]
        if not os.environ.get(key):
            return f"Optional local backend; configure {key} after starting it"
    return None
