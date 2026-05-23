from __future__ import annotations

from testrail_mcp_server.schemas import ToolSpec, get_read, list_read, mutation

SPECS: list[ToolSpec] = [
    list_read(
        "testrail_list_plans",
        "get_plans/{project_id}",
        ("project_id",),
        "plans",
        "List plans for a project.",
    ),
    get_read("testrail_get_plan", "get_plan/{plan_id}", ("plan_id",), "Get one plan."),
    mutation("testrail_add_plan", "add_plan/{project_id}", ("project_id",), "Create a plan."),
    mutation("testrail_update_plan", "update_plan/{plan_id}", ("plan_id",), "Update a plan."),
    mutation("testrail_close_plan", "close_plan/{plan_id}", ("plan_id",), "Close a plan."),
    mutation(
        "testrail_delete_plan",
        "delete_plan/{plan_id}",
        ("plan_id",),
        "Delete a plan.",
        destructive=True,
    ),
    mutation(
        "testrail_add_plan_entry", "add_plan_entry/{plan_id}", ("plan_id",), "Add a plan entry."
    ),
    mutation(
        "testrail_update_plan_entry",
        "update_plan_entry/{plan_id}/{entry_id}",
        ("plan_id", "entry_id"),
        "Update a plan entry.",
    ),
    mutation(
        "testrail_delete_plan_entry",
        "delete_plan_entry/{plan_id}/{entry_id}",
        ("plan_id", "entry_id"),
        "Delete a plan entry.",
        destructive=True,
    ),
]
