from __future__ import annotations

import re

import httpx
import respx

from testrail_mcp_server.server import execute_tool
from testrail_mcp_server.tools import all_specs


def spec(name: str):
    return next(item for item in all_specs() if item.name == name)


@respx.mock
def test_read_tool_with_mocked_data(config):
    respx.get(re.compile(r"https://example\.testrail\.io/index\.php.*get_projects")).mock(
        return_value=httpx.Response(
            200,
            json={
                "offset": 0,
                "limit": 2,
                "size": 1,
                "_links": {"next": None},
                "projects": [{"id": 1, "name": "Demo"}],
            },
        )
    )

    result = execute_tool(spec("testrail_list_projects"), {}, config)

    assert result["ok"] is True
    assert result["items"] == [{"id": 1, "name": "Demo"}]


def test_write_tool_blocked_by_default(config):
    result = execute_tool(
        spec("testrail_update_run"),
        {"run_id": 1, "payload": {"name": "new"}, "confirm": True, "dry_run": False},
        config,
    )

    assert result["ok"] is False
    assert result["error"]["type"] == "safety_gate_blocked"


def test_upload_tool_blocked_by_default(config):
    result = execute_tool(
        spec("testrail_add_result"),
        {"test_id": 1, "payload": {"status_id": 1}, "confirm": True, "dry_run": False},
        config,
    )

    assert result["ok"] is False
    assert "TESTRAIL_ALLOW_UPLOADS is not true." in result["error"]["reasons"]


def test_unsupported_tool_returns_clear_response(config):
    result = execute_tool(spec("testrail_get_case_history"), {}, config)

    assert result["ok"] is False
    assert result["unsupported"] is True
