from __future__ import annotations

from testrail_mcp_server.redact import redact_text, redact_value


def test_redacts_known_secret_text():
    assert (
        redact_text("failed with secret-api-key", ("secret-api-key",)) == "failed with [REDACTED]"
    )


def test_redacts_secret_fields_recursively():
    data = {"api_key": "abc", "nested": {"password": "pw", "name": "visible"}}

    assert redact_value(data) == {
        "api_key": "[REDACTED]",
        "nested": {"password": "[REDACTED]", "name": "visible"},
    }
