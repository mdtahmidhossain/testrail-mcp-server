from __future__ import annotations

from testrail_mcp_server.schemas import ToolSpec, get_read, list_read

SPECS: list[ToolSpec] = [
    list_read(
        "testrail_list_tests", "get_tests/{run_id}", ("run_id",), "tests", "List tests in a run."
    ),
    get_read("testrail_get_test", "get_test/{test_id}", ("test_id",), "Get one test."),
]
