from __future__ import annotations

from collections.abc import Mapping
from datetime import date, datetime
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from .redact import redact_value

COMPACT_FIELDS = (
    "id",
    "case_id",
    "test_id",
    "run_id",
    "plan_id",
    "project_id",
    "suite_id",
    "section_id",
    "milestone_id",
    "name",
    "title",
    "email",
    "is_completed",
    "status_id",
    "assignedto_id",
    "created_on",
    "updated_on",
    "url",
)


def json_safe(value: Any, secrets: tuple[str, ...] = ()) -> Any:
    if isinstance(value, BaseModel):
        return json_safe(value.model_dump(mode="json"), secrets)
    if isinstance(value, Mapping):
        return redact_value(
            {str(key): json_safe(item, secrets) for key, item in value.items()}, secrets
        )
    if isinstance(value, list):
        return [json_safe(item, secrets) for item in value]
    if isinstance(value, tuple | set | frozenset):
        return [json_safe(item, secrets) for item in value]
    if isinstance(value, datetime | date):
        return value.isoformat()
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, bytes):
        return {"type": "bytes", "size": len(value)}
    if value is None or isinstance(value, str | int | float | bool):
        return redact_value(value, secrets)
    return redact_value(str(value), secrets)


def compact_item(item: Any, *, include_raw: bool, secrets: tuple[str, ...] = ()) -> Any:
    safe = json_safe(item, secrets)
    if include_raw or not isinstance(safe, Mapping):
        return safe
    compact = {field: safe[field] for field in COMPACT_FIELDS if field in safe}
    return compact or safe
