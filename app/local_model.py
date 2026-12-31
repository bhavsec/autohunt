"""Local runtime configuration and default inference for AutoHunt."""

import os
from pathlib import Path
from urllib.parse import urlsplit

DEFAULT_LOCAL_BASE_URL = "http://192.168.2.251:8080/v1"
DEFAULT_LOCAL_MODEL = "NemoChonk-MXFP4-MOE"
DEFAULT_LOCAL_CONTEXT_WINDOW = 262144
DEFAULT_INFERENCE_MODEL = "opencode-go/deepseek-v4.1-flash"


def local_mode_enabled() -> bool:
    return os.environ.get("AUTOHUNT_LOCAL", "").strip().lower() in {"1", "true", "yes"}


def local_base_url() -> str:
    base = (
        os.environ.get("AUTOHUNT_LOCAL_BASE_URL", DEFAULT_LOCAL_BASE_URL)
        .strip()
        .rstrip("/")
    )
    parsed = urlsplit(base)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("AUTOHUNT_LOCAL_BASE_URL must be an HTTP(S) API base URL")
    return base


def local_api_key() -> str:
    # The OpenAI client requires a nonempty key even for an unauthenticated server.
    return os.environ.get("AUTOHUNT_LOCAL_API_KEY", "").strip() or "local"


def local_model_id(model: str | None = None) -> str:
    raw = (
        model
        or os.environ.get("AUTOHUNT_LOCAL_MODEL", "").strip()
        or DEFAULT_LOCAL_MODEL
    )
    return f"openai/{raw.removeprefix('openai/')}"


def _configure_capability_search_path() -> None:
    """Discover this checkout's capability bundles from any working directory."""
    bundled = Path(__file__).resolve().parents[1] / "capabilities"
    if not bundled.is_dir():
        return
    existing = [
        value.strip()
        for value in os.environ.get("AUTOHUNT_CAPABILITY_DIRS", "").split(os.pathsep)
        if value.strip()
    ]
    if bundled not in {Path(value).resolve() for value in existing}:
        # Keep explicit operator search paths ahead of the bundled fallback.
        os.environ["AUTOHUNT_CAPABILITY_DIRS"] = os.pathsep.join(
            [*existing, str(bundled)]
        )


def configure_local_model(model: str | None = None) -> str:
    """Configure inference without loading or modifying platform credentials."""
    local_base_url()  # Validate before starting the TUI.
    context = int(
        os.environ.get("AUTOHUNT_LOCAL_CONTEXT_WINDOW", DEFAULT_LOCAL_CONTEXT_WINDOW)
    )
    if context <= 0:
        raise ValueError("AUTOHUNT_LOCAL_CONTEXT_WINDOW must be positive")
    os.environ["AUTOHUNT_LOCAL"] = "1"
    os.environ.setdefault("LITELLM_LOCAL_MODEL_COST_MAP", "True")
    from autohunt.app.local_runtime import configure_local_tools

    configure_local_tools()
    _configure_capability_search_path()

    import litellm

    from autohunt.app.opencode_go import (
        canonical_go_model_id,
        is_go_model,
        load_go_environment,
    )

    load_go_environment()
    selected_model = model or DEFAULT_INFERENCE_MODEL
    selected_go_model = (
        canonical_go_model_id(selected_model) if is_go_model(selected_model) else None
    )
    model_id = local_model_id(None if selected_go_model else selected_model)
    litellm.register_model(
        {
            model_id: {
                "litellm_provider": "openai",
                "mode": "chat",
                "max_tokens": context,
                "max_input_tokens": context,
                "input_cost_per_token": 0,
                "output_cost_per_token": 0,
                "cache_creation_input_token_cost": 0,
                "cache_read_input_token_cost": 0,
            }
        }
    )
    return selected_go_model or model_id
