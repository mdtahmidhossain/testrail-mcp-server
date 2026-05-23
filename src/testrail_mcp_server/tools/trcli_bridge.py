from __future__ import annotations

from testrail_mcp_server.schemas import ParamSpec, ToolSpec, bool_param, custom, str_param

SPECS: list[ToolSpec] = [
    custom(
        "testrail_trcli_detect",
        "Detect local TRCLI availability without running uploads.",
        "read",
        operation="trcli_detect",
    ),
    custom(
        "testrail_trcli_validate_report",
        "Validate report file shape locally without contacting TestRail.",
        "read",
        operation="trcli_validate_report",
        params=(
            str_param("report_path"),
            str_param("parser", required=False, default="parse_junit"),
        ),
    ),
    custom(
        "testrail_trcli_preview_upload",
        "Preview a TRCLI upload command and report shape without executing upload.",
        "read",
        operation="trcli_preview_upload",
        params=(
            str_param("report_path"),
            str_param("parser", required=False, default="parse_junit"),
            str_param("title", required=False, default=None),
            ParamSpec("project_id", "int", required=False, default=None),
            str_param("project_name", required=False, default=None),
            str_param("case_matcher", required=False, default=None),
            str_param("special_parser", required=False, default=None),
        ),
    ),
    custom(
        "testrail_trcli_build_upload_command",
        "Build a redacted TRCLI upload argv; does not execute.",
        "read",
        operation="trcli_build_upload_command",
        params=(
            str_param("report_path"),
            str_param("parser", required=False, default="parse_junit"),
            str_param("title", required=False, default=None),
            ParamSpec("project_id", "int", required=False, default=None),
            str_param("project_name", required=False, default=None),
            str_param("case_matcher", required=False, default=None),
            str_param("special_parser", required=False, default=None),
        ),
    ),
    custom(
        "testrail_trcli_upload_results",
        "Execute TRCLI upload only after mutation/upload safety gates pass.",
        "upload",
        operation="trcli_upload_results",
        params=(
            str_param("report_path"),
            str_param("parser", required=False, default="parse_junit"),
            str_param("title", required=False, default=None),
            ParamSpec("project_id", "int", required=False, default=None),
            str_param("project_name", required=False, default=None),
            str_param("case_matcher", required=False, default=None),
            str_param("special_parser", required=False, default=None),
            bool_param("confirm", default=False),
            bool_param("dry_run", default=True),
        ),
        limitations="Runs only fixed TRCLI argv with no shell and never runs report producers.",
    ),
]
