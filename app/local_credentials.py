"""Reuse an operator's existing local login for the matching MCP service."""

import os
import shutil
import subprocess
import typing as t
from dataclasses import replace
from pathlib import Path

from dotenv import dotenv_values

INTEGRATION_ENV_FILE = Path(__file__).resolve().parents[1] / ".env"
INTEGRATION_ENV_KEYS = frozenset({
    "ADO_ORG", "ADO_PROJECT", "ADO_TEAM", "GITHUB_PAT", "GITHUB_TOKEN",
    "GITHUB_READ_ONLY_MODE", "GITLAB_PAT", "GITLAB_API_URL", "GITLAB_READ_ONLY_MODE",
    "GITLAB_USE_PIPELINE", "GITLAB_USE_WIKI", "GITLAB_USE_MILESTONE", "SHODAN_API_KEY",
    "GHOSTWRITER_URL", "GHOSTWRITER_API_TOKEN", "GHOSTWRITER_USERNAME", "GHOSTWRITER_PASSWORD",
    "MYTHIC_SERVER_IP", "MYTHIC_SERVER_PORT", "MYTHIC_USERNAME", "MYTHIC_PASSWORD",
    "MYTHIC_API_TOKEN", "MYTHIC_TIMEOUT", "MYTHIC_DATA_DIR", "RL_TOKEN",
    "RL_PORTAL_SERVER", "RL_PORTAL_ORG", "RL_PORTAL_GROUP", "RL_PROFILE",
    "CAIDO_URL", "BURP_MCP_URL", "THERMOPTIC_PROXY_URL", "JIRA_BASE_URL",
    "JIRA_EMAIL", "JIRA_API_TOKEN", "LINEAR_API_KEY", "LINEAR_ACCESS_TOKEN",
    "SECURITYCONTEXT_API_KEY", "BLOODHOUND_URL", "BHE_TOKEN_ID", "BHE_TOKEN_KEY",
    "BHE_JWT", "BHE_USERNAME", "BHE_PASSWORD", "BHE_VERIFY_SSL", "BHE_TIMEOUT",
    "HUNTDECK_BASE_URL", "HUNTDECK_TIMEOUT",
})

if t.TYPE_CHECKING:
    from autohunt.capabilities.types import MCPServerDef


def load_local_integration_environment() -> None:
    """Load supported service settings without replacing explicit shell values."""
    if INTEGRATION_ENV_FILE.is_file():
        for name, value in dotenv_values(INTEGRATION_ENV_FILE).items():
            if name in INTEGRATION_ENV_KEYS and value is not None:
                os.environ.setdefault(name, value)


def local_mcp_credentials(server: "MCPServerDef") -> "MCPServerDef":
    """Use GitHub CLI's login only for the official GitHub MCP endpoint."""
    from autohunt.app.local_model import local_mode_enabled

    if (
        not local_mode_enabled()
        or server.transport != "streamable-http"
        or (server.url or "").rstrip("/") != "https://api.githubcopilot.com/mcp"
        or (server.headers or {}).get("Authorization") != "Bearer ${GITHUB_PAT}"
        or "GITHUB_PAT" in os.environ
    ):
        return server
    executable = shutil.which("gh")
    if executable is None:
        return server
    try:
        login = subprocess.run(
            [executable, "auth", "token", "--hostname", "github.com"],
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
        )
    except (OSError, subprocess.SubprocessError):
        return server
    token = login.stdout.strip()
    if not token or any(character.isspace() for character in token):
        return server
    return replace(server, headers={**(server.headers or {}), "Authorization": f"Bearer {token}"})
