from __future__ import annotations

from testrail_mcp_server.schemas import ToolSpec, get_read, list_read, mutation

SPECS: list[ToolSpec] = [
    list_read(
        "testrail_list_runs",
        "get_runs/{project_id}",
        ("project_id",),
        "runs",
        "List runs for a project.",
    ),
    get_read("testrail_get_run", "get_run/{run_id}", ("run_id",), "Get one run."),
    mutation("testrail_add_run", "add_run/{project_id}", ("project_id",), "Create a run."),
    mutation("testrail_update_run", "update_run/{run_id}", ("run_id",), "Update a run."),
    mutation("testrail_close_run", "close_run/{run_id}", ("run_id",), "Close a run."),
    mutation(
        "testrail_delete_run", "delete_run/{run_id}", ("run_id",), "Delete a run.", destructive=True
    ),
]
