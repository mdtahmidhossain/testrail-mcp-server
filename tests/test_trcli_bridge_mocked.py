from __future__ import annotations

from pathlib import Path

from testrail_mcp_server.server import execute_tool
from testrail_mcp_server.tools import all_specs


def spec(name: str):
    return next(item for item in all_specs() if item.name == name)


def test_trcli_preview_upload_does_not_execute(config_root, config):
    report = config_root / "report.xml"
    report.write_text("<testsuites />", encoding="utf-8")

    result = execute_tool(
        spec("testrail_trcli_preview_upload"),
        {"report_path": "report.xml", "parser": "parse_junit", "project_id": 1, "title": "Preview"},
        config,
    )

    assert result["ok"] is True
    assert result["executed"] is False
    assert "$TESTRAIL_API_KEY" in result["argv"]


def test_trcli_upload_results_dry_run_returns_preflight(config_root, config):
    report = config_root / "report.xml"
    report.write_text("<testsuites />", encoding="utf-8")

    result = execute_tool(
        spec("testrail_trcli_upload_results"),
        {
            "report_path": "report.xml",
            "parser": "parse_junit",
            "project_id": 1,
            "confirm": False,
            "dry_run": True,
        },
        config,
    )

    assert result["executed"] is False
    assert result["dry_run"] is True
    assert "$TESTRAIL_API_KEY" in result["argv"]


def test_trcli_report_path_outside_root_blocked(tmp_path: Path, config):
    outside = tmp_path.parent / "outside.xml"
    outside.write_text("<testsuites />", encoding="utf-8")

    result = execute_tool(
        spec("testrail_trcli_validate_report"),
        {"report_path": str(outside), "parser": "parse_junit"},
        config,
    )

    assert result["ok"] is False
    assert result["error"]["type"] == "report_path_blocked"
