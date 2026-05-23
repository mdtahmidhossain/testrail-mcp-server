from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any

SECRET_FIELD_RE = re.compile(
    r"(api[_-]?key|token|password|secret|authorization|cookie|session)", re.IGNORECASE
)


def redact_text(value: str, secrets: list[str] | tuple[str, ...] = ()) -> str:
    redacted = value
    for secret in secrets:
        if secret:
            redacted = redacted.replace(secret, "[REDACTED]")
    redacted = re.sub(
        r"(?i)(authorization:\s*(?:basic|bearer)\s+)[A-Za-z0-9._~+/=-]+",
        r"\1[REDACTED]",
        redacted,
    )
    redacted = re.sub(
        r"(?i)((?:api[_-]?key|token|password|secret)=)[^&\s]+",
        r"\1[REDACTED]",
        redacted,
    )
    return redacted


def redact_value(value: Any, secrets: list[str] | tuple[str, ...] = ()) -> Any:
    if isinstance(value, str):
        return redact_text(value, secrets)
    if isinstance(value, Mapping):
        return {
            key: "[REDACTED]" if SECRET_FIELD_RE.search(str(key)) else redact_value(item, secrets)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact_value(item, secrets) for item in value]
    if isinstance(value, tuple):
        return tuple(redact_value(item, secrets) for item in value)
    return value
