from __future__ import annotations

from testrail_mcp_server.schemas import ToolSpec, id_param, list_read, unsupported

SPECS: list[ToolSpec] = [
    list_read(
        "testrail_list_reports",
        "get_reports/{project_id}",
        ("project_id",),
        "reports",
        "List API-available reports for a project if supported.",
    ),
    unsupported(
        "testrail_get_report",
        "Get one report if supported.",
        "No stable get_report endpoint was verified in the current public API docs.",
    ),
    ToolSpec(
        name="testrail_run_report",
        description="Run an on-demand report template.",
        classification="write",
        method="GET",
        endpoint="run_report/{report_template_id}",
        path_params=("report_template_id",),
        params=(id_param("report_template_id"),),
        limitations="Generates an on-demand report; safety-gated even though TestRail uses GET.",
    ),
]
