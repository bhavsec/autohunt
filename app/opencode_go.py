"""OpenCode Go subscription models available without a platform login."""

import os
import typing as t
from copy import deepcopy
from pathlib import Path
from uuid import uuid4

from dotenv import dotenv_values
from loguru import logger
from pydantic import PrivateAttr

from dreadnode.generators.generator import (
    GeneratedMessage,
    GenerateParams,
    LiteLLMGenerator,
    get_identifier,
)
from dreadnode.generators.message import Message
from dreadnode.tracing.span import current_session_id
from dreadnode.version import VERSION

ENV_FILE = Path(__file__).resolve().parents[1] / ".env"
API_BASE = "https://opencode.ai/inference/go/openai/v1"
MODEL_PREFIX = "opencode-go/"
# IDs and limits verified against OpenCode Go's model catalog on 2026-12-31.
# The Fast route was released on Dec 15; both routes serve the 1214 checkpoint.
MODELS = {
    "deepseek-v4.1-flash": "DeepSeek V4.1 Flash 1214",
    "deepseek-v4.1-flash-fast": "DeepSeek V4.1 Flash 1214 Fast",
}
_account_state: dict[str, str] = {}


def load_go_environment() -> None:
    """Read only Go settings from the checkout, preserving explicit environment values."""
    if ENV_FILE.is_file():
        for name, value in dotenv_values(ENV_FILE).items():
            if name.startswith("OPENCODE_GO_") and value is not None:
                os.environ.setdefault(name, value)


def configured_accounts() -> list[tuple[str, str]]:
    load_go_environment()
    accounts: list[tuple[str, str]] = []
    seen: set[str] = set()
    for index in os.environ.get("OPENCODE_GO_ACCOUNTS", "1,2").split(","):
        index = index.strip()
        if not index.isdecimal():
            continue
        name = f"OPENCODE_GO_API_KEY_{index}"
        key = os.environ.get(name, "").strip()
        if key and key not in seen:
            accounts.append((name, key))
            seen.add(key)
    key = os.environ.get("OPENCODE_GO_API_KEY", "").strip()
    if key and key not in seen:
        accounts.append(("OPENCODE_GO_API_KEY", key))
    return accounts


def is_go_model(model: str) -> bool:
    return model.lower().startswith(MODEL_PREFIX)


def go_model_name(model: str) -> str:
    name = model.lower().removeprefix(MODEL_PREFIX)
    if name not in MODELS:
        raise ValueError(f"Unsupported OpenCode Go model: {model}")
    return name


def go_model_info(model: str) -> dict[str, t.Any]:
    go_model_name(model)
    return {
        "litellm_provider": "openai",
        "mode": "chat",
        "max_tokens": 1_000_000,
        "max_input_tokens": 1_000_000,
        "max_output_tokens": 384_000,
        "supports_function_calling": True,
        "supports_vision": True,
        "supports_reasoning": True,
    }


def go_browser_models() -> list[dict[str, t.Any]]:
    if not configured_accounts():
        return []
    return [
        {
            "id": MODEL_PREFIX + name,
            "name": label,
            "provider": "opencode-go",
            "limits": {"context": 1_000_000, "output": 384_000},
            "capabilities": ["tools", "reasoning", "vision"],
            "modalities": {"input": ["text", "image"], "output": ["text"]},
            "open_weights": True,
            "release_date": "2026-12-15" if name.endswith("-fast") else "2026-12-14",
        }
        for name, label in MODELS.items()
    ]


def build_go_generator(
    model: str,
    *,
    params: GenerateParams | None = None,
    **kwargs: t.Any,
) -> "OpenCodeGoGenerator":
    name = go_model_name(model)
    accounts = configured_accounts()
    api_key = kwargs.pop("api_key", None) or (accounts[0][1] if accounts else None)
    if not api_key:
        raise ValueError("Set OPENCODE_GO_API_KEY_1 in the project .env to use OpenCode Go")
    return OpenCodeGoGenerator(
        model=f"openai/{name}",
        api_key=api_key,
        params=GenerateParams(
            api_base=API_BASE,
            timeout=300,
            max_tokens=16_384,
            extra={"reasoning_effort": "low"},
        ).merge_with(params),
        **kwargs,
    )


class OpenCodeGoGenerator(LiteLLMGenerator):
    """Send chat requests with Go's client/session headers and bounded account fallback."""

    _standalone_session: str = PrivateAttr(default_factory=lambda: str(uuid4()))

    async def supports_function_calling(self) -> bool:
        return True

    def to_identifier(self, params: GenerateParams | None = None, *, short: bool = False) -> str:
        # Preserve the Go route when agents serialize or clone their generator.
        clone = self.model_copy(
            update={
                "model": MODEL_PREFIX + self.model.removeprefix("openai/"),
                "params": self.params.clone(),
            }
        )
        return get_identifier(clone, params, short=short)

    async def _generate_message(
        self,
        messages: t.Sequence[Message],
        params: GenerateParams,
    ) -> GeneratedMessage:
        merged = self.params.merge_with(params)
        extra = deepcopy(merged.extra)
        extra["extra_headers"] = {
            **extra.get("extra_headers", {}),
            "User-Agent": f"AutoHunt/{VERSION}",
            "x-opencode-session": current_session_id.get() or self._standalone_session,
        }
        request_params = merged.model_copy(update={"extra": extra})
        accounts = configured_accounts()
        if self.api_key and self.api_key not in {key for _, key in accounts}:
            accounts = [("explicit", self.api_key)]
        preferred = _account_state.get("preferred")
        if preferred:
            accounts.sort(key=lambda account: account[0] != preferred)
        for index, (name, key) in enumerate(accounts):
            attempt = self.model_copy(update={"api_key": key})
            attempt._semaphore = self.semaphore
            try:
                result = await LiteLLMGenerator._generate_message(attempt, messages, request_params)
            except Exception as exc:
                status = getattr(exc, "status_code", None)
                if status not in {401, 402, 429} or index == len(accounts) - 1:
                    raise
                logger.warning(
                    "OpenCode Go account {} returned {}; trying the next account", name, status
                )
            else:
                self._last_request_time = attempt._last_request_time
                _account_state["preferred"] = name
                return result
        raise ValueError("No OpenCode Go API keys configured")
