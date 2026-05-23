from __future__ import annotations

from dataclasses import dataclass
from typing import Any


class TestRailMCPError(Exception):
    """Base exception for expected server errors."""


class ConfigError(TestRailMCPError):
    """Configuration loading or validation failed."""


class SafetyError(TestRailMCPError):
    """A safety gate blocked execution."""


@dataclass(slots=True)
class TestRailAPIError(TestRailMCPError):
    method: str
    endpoint: str
    status_code: int | None
    message: str
    target_ids: dict[str, Any] | None = None
    hint: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "ok": False,
            "error": {
                "type": "testrail_api_error",
                "method": self.method,
                "endpoint": self.endpoint,
                "status_code": self.status_code,
                "message": self.message,
                "target_ids": self.target_ids or {},
                "hint": self.hint
                or "Check credentials, permissions, target IDs, and TestRail API availability.",
            },
        }

    def __str__(self) -> str:
        status = self.status_code if self.status_code is not None else "unknown"
        return f"{self.method} {self.endpoint} failed with status {status}: {self.message}"
