from __future__ import annotations

from datetime import datetime
from pathlib import Path

from testrail_mcp_server.serialize import compact_item, json_safe


def test_json_safe_converts_non_json_types_and_redacts():
    value = {
        "when": datetime(2026, 5, 24, 1, 2, 3),
        "path": Path("x"),
        "token": "secret",
        "nested": {"message": "secret"},
    }

    assert json_safe(value, ("secret",)) == {
        "when": "2026-05-24T01:02:03",
        "path": "x",
        "token": "[REDACTED]",
        "nested": {"message": "[REDACTED]"},
    }


def test_compact_item_keeps_common_fields_only_by_default():
    item = {"id": 1, "name": "Run", "custom_large": "x"}

    assert compact_item(item, include_raw=False) == {"id": 1, "name": "Run"}
    assert compact_item(item, include_raw=True)["custom_large"] == "x"
