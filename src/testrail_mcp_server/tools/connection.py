from __future__ import annotations

from testrail_mcp_server.schemas import ToolSpec, bool_param, custom

SPECS: list[ToolSpec] = [
    custom(
        "testrail_ping",
        "Call a minimal TestRail read endpoint to verify connectivity.",
        "read",
        operation="ping",
    ),
    custom(
        "testrail_connection_status",
        "Return redacted configuration and safety status.",
        "read",
        operation="connection_status",
    ),
    custom(
        "testrail_get_instance_info",
        "Return redacted local TestRail connection metadata.",
        "read",
        operation="instance_info",
    ),
    custom(
        "testrail_get_api_capabilities",
        "Return implemented tool coverage and known unsupported endpoint notes.",
        "read",
        operation="api_capabilities",
        params=(bool_param("include_tools", default=True),),
    ),
]
