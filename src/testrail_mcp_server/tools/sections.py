from __future__ import annotations

from testrail_mcp_server.schemas import ParamSpec, ToolSpec, get_read, list_read, mutation

SPECS: list[ToolSpec] = [
    list_read(
        "testrail_list_sections",
        "get_sections/{project_id}",
        ("project_id",),
        "sections",
        "List sections for a project, optionally filtered by suite_id.",
        extra_params=(ParamSpec("suite_id", "int", required=False, default=None),),
    ),
    get_read(
        "testrail_get_section", "get_section/{section_id}", ("section_id",), "Get one section."
    ),
    mutation(
        "testrail_add_section", "add_section/{project_id}", ("project_id",), "Create a section."
    ),
    mutation(
        "testrail_update_section",
        "update_section/{section_id}",
        ("section_id",),
        "Update a section.",
    ),
    mutation(
        "testrail_move_section", "move_section/{section_id}", ("section_id",), "Move a section."
    ),
    mutation(
        "testrail_delete_section",
        "delete_section/{section_id}",
        ("section_id",),
        "Delete a section.",
        destructive=True,
    ),
]
