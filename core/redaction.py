"""Credential redaction for logs and telemetry.

The rules live in :mod:`dreadnode_workflow_core.redaction`, shared with the API so
the SDK and the platform mask the same things; this module is the SDK's import
path for them.
"""

from dreadnode_workflow_core.redaction import (
    REDACTED,
    is_secret_arg_name,
    redact_arguments,
    redact_command_string,
    redact_command_tokens,
    redact_credential_patterns,
    redact_text,
    redact_tool_arguments,
    redact_values,
)

__all__ = [
    "REDACTED",
    "is_secret_arg_name",
    "redact_arguments",
    "redact_command_string",
    "redact_command_tokens",
    "redact_credential_patterns",
    "redact_text",
    "redact_tool_arguments",
    "redact_values",
]
