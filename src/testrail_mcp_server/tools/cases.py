from __future__ import annotations

from testrail_mcp_server.schemas import (
    ParamSpec,
    ToolSpec,
    get_read,
    list_read,
    mutation,
    str_param,
    unsupported,
)

SPECS: list[ToolSpec] = [
    list_read(
        "testrail_list_cases",
        "get_cases/{project_id}",
        ("project_id",),
        "cases",
        "List cases for a project, optionally filtered by suite/section and other query filters.",
        extra_params=(
            ParamSpec("suite_id", "int", required=False, default=None),
            ParamSpec("section_id", "int", required=False, default=None),
        ),
    ),
    get_read("testrail_get_case", "get_case/{case_id}", ("case_id",), "Get one test case."),
    ToolSpec(
        name="testrail_search_cases",
        description="Search cases by title/refs text after fetching a bounded page set.",
        classification="read",
        endpoint="get_cases/{project_id}",
        path_params=("project_id",),
        params=(
            ParamSpec("project_id", "int"),
            str_param("query"),
            ParamSpec("suite_id", "int", required=False, default=None),
            ParamSpec("section_id", "int", required=False, default=None),
        ),
        collection_key="cases",
        operation="search_cases",
    ),
    unsupported(
        "testrail_get_case_history",
        "Return case history if supported.",
        "Case history endpoint varies by TestRail version and is not implemented in this server.",
    ),
    mutation("testrail_add_case", "add_case/{section_id}", ("section_id",), "Create a test case."),
    mutation("testrail_update_case", "update_case/{case_id}", ("case_id",), "Update a test case."),
    mutation(
        "testrail_update_cases",
        "update_cases/{suite_id}",
        ("suite_id",),
        "Bulk-update cases in a suite with one shared payload.",
    ),
    unsupported(
        "testrail_copy_case",
        "Copy a case if supported.",
        "Single-case copy endpoint is not implemented; use TestRail UI or version-specific API if available.",
    ),
    unsupported(
        "testrail_move_case",
        "Move a case if supported.",
        "Single-case move endpoint is not implemented; use TestRail UI or version-specific API if available.",
    ),
    mutation(
        "testrail_delete_case",
        "delete_case/{case_id}",
        ("case_id",),
        "Delete a test case.",
        destructive=True,
    ),
    unsupported(
        "testrail_get_shared_step",
        "Get a shared step.",
        "Shared step endpoints are version-dependent and not implemented in this server.",
    ),
    unsupported(
        "testrail_list_shared_steps",
        "List shared steps.",
        "Shared step endpoints are version-dependent and not implemented in this server.",
    ),
    unsupported(
        "testrail_add_shared_step",
        "Add a shared step.",
        "Shared step endpoints are version-dependent and not implemented in this server.",
    ),
    unsupported(
        "testrail_update_shared_step",
        "Update a shared step.",
        "Shared step endpoints are version-dependent and not implemented in this server.",
    ),
    unsupported(
        "testrail_delete_shared_step",
        "Delete a shared step.",
        "Shared step endpoints are version-dependent and not implemented in this server.",
    ),
]
