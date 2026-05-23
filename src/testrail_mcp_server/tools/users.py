from __future__ import annotations

from testrail_mcp_server.schemas import ParamSpec, ToolSpec, get_read, list_read, str_param

SPECS: list[ToolSpec] = [
    list_read(
        "testrail_list_users",
        "get_users",
        (),
        "users",
        "List users. Non-admin users may need project_id.",
        extra_params=(ParamSpec("project_id", "int", required=False, default=None),),
    ),
    get_read("testrail_get_user", "get_user/{user_id}", ("user_id",), "Get one user."),
    ToolSpec(
        name="testrail_find_user_by_email",
        description="Find a user by email using get_users or get_users/{project_id}.",
        classification="read",
        endpoint="get_users",
        params=(str_param("email"), ParamSpec("project_id", "int", required=False, default=None)),
        collection_key="users",
        operation="find_user_by_email",
    ),
]
