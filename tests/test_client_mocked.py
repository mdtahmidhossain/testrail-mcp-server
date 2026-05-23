from __future__ import annotations

import re

import httpx
import pytest
import respx

from testrail_mcp_server.client import TestRailClient as TRClient
from testrail_mcp_server.errors import TestRailAPIError as TRAPIError


@respx.mock
def test_client_get_uses_testrail_api_path_and_auth(config):
    route = respx.get(re.compile(r"https://example\.testrail\.io/index\.php.*get_case/1")).mock(
        return_value=httpx.Response(200, json={"id": 1, "title": "Case"})
    )

    with TRClient(config) as client:
        result = client.get("get_case/1")

    assert result == {"id": 1, "title": "Case"}
    assert route.called
    assert route.calls[0].request.headers["authorization"].startswith("Basic ")


@respx.mock
def test_client_api_error_is_structured_and_redacted(config):
    respx.get(re.compile(r"https://example\.testrail\.io/index\.php.*get_case/99")).mock(
        return_value=httpx.Response(400, json={"error": "bad secret-api-key"})
    )

    with TRClient(config) as client, pytest.raises(TRAPIError) as excinfo:
        client.get("get_case/99")

    assert excinfo.value.status_code == 400
    assert "secret-api-key" not in excinfo.value.message
    assert "[REDACTED]" in excinfo.value.message
