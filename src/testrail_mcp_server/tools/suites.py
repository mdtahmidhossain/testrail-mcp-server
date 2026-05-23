from __future__ import annotations

from testrail_mcp_server.schemas import ToolSpec, get_read, list_read, mutation

SPECS: list[ToolSpec] = [
    list_read(
        "testrail_list_suites",
        "get_suites/{project_id}",
        ("project_id",),
        "suites",
        "List suites for a project.",
    ),
    get_read("testrail_get_suite", "get_suite/{suite_id}", ("suite_id",), "Get one suite."),
    mutation("testrail_add_suite", "add_suite/{project_id}", ("project_id",), "Create a suite."),
    mutation("testrail_update_suite", "update_suite/{suite_id}", ("suite_id",), "Update a suite."),
    mutation(
        "testrail_delete_suite",
        "delete_suite/{suite_id}",
        ("suite_id",),
        "Delete a suite.",
        destructive=True,
    ),
]
