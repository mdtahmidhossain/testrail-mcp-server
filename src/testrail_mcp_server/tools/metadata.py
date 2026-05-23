from __future__ import annotations

from testrail_mcp_server.schemas import ParamSpec, ToolSpec, list_read, unsupported

SPECS: list[ToolSpec] = [
    ToolSpec("testrail_list_statuses", "List test statuses.", "read", endpoint="get_statuses"),
    ToolSpec("testrail_list_priorities", "List priorities.", "read", endpoint="get_priorities"),
    ToolSpec("testrail_list_case_types", "List case types.", "read", endpoint="get_case_types"),
    ToolSpec("testrail_list_case_fields", "List case fields.", "read", endpoint="get_case_fields"),
    ToolSpec(
        "testrail_list_result_fields", "List result fields.", "read", endpoint="get_result_fields"
    ),
    list_read(
        "testrail_list_config_groups",
        "get_configs/{project_id}",
        ("project_id",),
        "configs",
        "List configuration groups and configs for a project.",
    ),
    list_read(
        "testrail_list_configs",
        "get_configs/{project_id}",
        ("project_id",),
        "configs",
        "List configurations for a project; TestRail returns grouped configs.",
        extra_params=(ParamSpec("config_group_id", "int", required=False, default=None),),
    ),
    list_read(
        "testrail_list_templates",
        "get_templates/{project_id}",
        ("project_id",),
        "templates",
        "List templates for a project.",
    ),
    unsupported(
        "testrail_list_case_statuses",
        "List enterprise case statuses.",
        "Not part of the requested stable metadata tool set; add later if enterprise case approval workflows are required.",
    ),
]
