from __future__ import annotations

from testrail_mcp_server.schemas import ToolSpec, get_read, list_read, mutation, str_param

SPECS: list[ToolSpec] = [
    list_read("testrail_list_projects", "get_projects", (), "projects", "List TestRail projects."),
    get_read(
        "testrail_get_project",
        "get_project/{project_id}",
        ("project_id",),
        "Get one TestRail project.",
    ),
    ToolSpec(
        name="testrail_search_projects",
        description="Search projects by case-insensitive name substring.",
        classification="read",
        endpoint="get_projects",
        params=(str_param("query"),),
        collection_key="projects",
        operation="search_projects",
    ),
    mutation("testrail_add_project", "add_project", (), "Create a TestRail project."),
    mutation(
        "testrail_update_project",
        "update_project/{project_id}",
        ("project_id",),
        "Update a TestRail project.",
    ),
    mutation(
        "testrail_delete_project",
        "delete_project/{project_id}",
        ("project_id",),
        "Delete a TestRail project.",
        destructive=True,
    ),
]
