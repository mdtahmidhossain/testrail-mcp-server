from __future__ import annotations

from testrail_mcp_server.schemas import ToolSpec, get_read, list_read, mutation

SPECS: list[ToolSpec] = [
    list_read(
        "testrail_list_milestones",
        "get_milestones/{project_id}",
        ("project_id",),
        "milestones",
        "List milestones for a project.",
    ),
    get_read(
        "testrail_get_milestone",
        "get_milestone/{milestone_id}",
        ("milestone_id",),
        "Get one milestone.",
    ),
    mutation(
        "testrail_add_milestone",
        "add_milestone/{project_id}",
        ("project_id",),
        "Create a milestone.",
    ),
    mutation(
        "testrail_update_milestone",
        "update_milestone/{milestone_id}",
        ("milestone_id",),
        "Update a milestone.",
    ),
    mutation(
        "testrail_delete_milestone",
        "delete_milestone/{milestone_id}",
        ("milestone_id",),
        "Delete a milestone.",
        destructive=True,
    ),
]
