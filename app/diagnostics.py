"""Credential redaction shared by runtime diagnostics and bug reports."""

from dreadnode.core.redaction import redact_text

_REDACTED = "[REDACTED]"


def redact_sensitive_text(value: str) -> str:
    """Redact common credentials without dumping or inspecting environment state."""
    return redact_text(value, placeholder=_REDACTED)
