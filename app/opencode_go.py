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
MODELS = {
    "deepseek-v4.1-flash": "DeepSeek V4.1 Flash 1214",
}
_account_state: dict[str, str] = {}


class GoQuotaExhaustedError(RuntimeError):
    """Every configured Go account rejected the request for quota or rate limits."""

    status_code = 429

    def __init__(self, accounts: list[str]) -> None:
        labels = [name.replace("OPENCODE_GO_API_KEY_", "Account ") for name in accounts]
        super().__init__(
            "OpenCode Go quota or rate limit reached on all configured accounts "
            f"({', '.join(labels)}). Try again after the Go allowance resets."
        )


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


def normalize_go_model_id(model: str) -> str:
    """Migrate retired Fast selections to standard while retaining their account."""
    if is_go_model(model) and model.lower().rsplit("/", 1)[-1] == "deepseek-v4.1-flash-fast":
        return model.lower().removesuffix("-fast")
    return model


def go_model_route(model: str) -> tuple[str, str | None]:
    name = normalize_go_model_id(model).lower().removeprefix(MODEL_PREFIX)
    account = None
    if "/" in name:
        qualifier, name = name.split("/", 1)
        account = qualifier.removeprefix("account-")
        if not qualifier.startswith("account-") or (
            account != "default" and (not account.isdecimal() or int(account) < 1)
        ):
            raise ValueError(f"Unsupported OpenCode Go account: {qualifier}")
    if name not in MODELS:
        raise ValueError(f"Unsupported OpenCode Go model: {model}")
    return name, account


def go_model_name(model: str) -> str:
    return go_model_route(model)[0]


def canonical_go_model_id(model: str) -> str:
    name, account = go_model_route(model)
    qualifier = f"account-{account}/" if account is not None else ""
    return MODEL_PREFIX + qualifier + name


def _account_variable(account: str) -> str:
    return "OPENCODE_GO_API_KEY" if account == "default" else f"OPENCODE_GO_API_KEY_{account}"


def accounts_for_model(model: str, *, fallback: bool = False) -> list[tuple[str, str]]:
    _, account = go_model_route(model)
    accounts = configured_accounts()
    if account is not None:
        variable = _account_variable(account)
        selected = [item for item in accounts if item[0] == variable]
        if fallback:
            return selected + [item for item in accounts if item[0] != variable]
        return selected
    return accounts


def missing_credentials_message(model: str) -> str:
    _, account = go_model_route(model)
    variable = _account_variable(account) if account is not None else "OPENCODE_GO_API_KEY_1"
    return f"Configure {variable} in the project .env and OPENCODE_GO_ACCOUNTS to use this Go model"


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
    accounts = configured_accounts()
    if not accounts:
        return []
    routes = [(None, "Auto")]
    for variable, _ in accounts:
        account = (
            variable.removeprefix("OPENCODE_GO_API_KEY_")
            if variable != "OPENCODE_GO_API_KEY"
            else "default"
        )
        routes.append((account, f"Account {account}"))
    return [
        {
            "id": MODEL_PREFIX + (f"account-{account}/" if account is not None else "") + name,
            "name": f"{route_label} · {label}",
            "provider": "opencode-go",
            "limits": {"context": 1_000_000, "output": 384_000},
            "capabilities": ["tools", "reasoning", "vision"],
            "modalities": {"input": ["text", "image"], "output": ["text"]},
            "open_weights": True,
            "release_date": "2026-12-14",
        }
        for account, route_label in routes
        for name, label in MODELS.items()
    ]


def build_go_generator(
    model: str,
    *,
    params: GenerateParams | None = None,
    **kwargs: t.Any,
) -> "OpenCodeGoGenerator":
    name, account = go_model_route(model)
    accounts = accounts_for_model(model)
    explicit_key = kwargs.pop("api_key", None)
    if account is not None and explicit_key and (not accounts or explicit_key != accounts[0][1]):
        raise ValueError("An account-specific Go model must use that account's configured API key")
    api_key = explicit_key or (accounts[0][1] if accounts else None)
    if not api_key:
        raise ValueError(missing_credentials_message(model))
    generator = OpenCodeGoGenerator(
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
    generator._account = account
    return generator


class OpenCodeGoGenerator(LiteLLMGenerator):
    """Send chat requests with Go's client/session headers and bounded account fallback."""

    _standalone_session: str = PrivateAttr(default_factory=lambda: str(uuid4()))
    _account: str | None = PrivateAttr(default=None)

    async def supports_function_calling(self) -> bool:
        return True

    def to_identifier(self, params: GenerateParams | None = None, *, short: bool = False) -> str:
        # Preserve the Go route when agents serialize or clone their generator.
        clone = self.model_copy(
            update={
                "model": MODEL_PREFIX
                + (f"account-{self._account}/" if self._account is not None else "")
                + self.model.removeprefix("openai/"),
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
        accounts = accounts_for_model(self.to_identifier(short=True), fallback=True)
        if (
            self._account is None
            and self.api_key
            and self.api_key not in {key for _, key in accounts}
        ):
            accounts = [("explicit", self.api_key)]
        preference_key = f"preferred:{self._account}" if self._account is not None else "preferred"
        preferred = _account_state.get(preference_key)
        if preferred:
            accounts.sort(key=lambda account: account[0] != preferred)
        quota_limited: list[str] = []
        for index, (name, key) in enumerate(accounts):
            attempt = self.model_copy(update={"api_key": key})
            attempt._semaphore = self.semaphore
            try:
                result = await LiteLLMGenerator._generate_message(attempt, messages, request_params)
            except Exception as exc:
                status = getattr(exc, "status_code", None)
                if status in {402, 429}:
                    quota_limited.append(name)
                if index == len(accounts) - 1 and len(quota_limited) == len(accounts):
                    raise GoQuotaExhaustedError(quota_limited) from exc
                if status not in {402, 429} or index == len(accounts) - 1:
                    raise
                logger.warning(
                    "OpenCode Go account {} returned {}; trying the next account", name, status
                )
            else:
                self._last_request_time = attempt._last_request_time
                _account_state[preference_key] = name
                return result
        raise ValueError(missing_credentials_message(self.to_identifier(short=True)))
