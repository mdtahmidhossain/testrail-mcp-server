from __future__ import annotations

from testrail_mcp_server.schemas import ToolSpec, get_read, list_read, mutation

SPECS: list[ToolSpec] = [
    get_read("testrail_get_result", "get_result/{result_id}", ("result_id",), "Get one result."),
    list_read(
        "testrail_list_results",
        "get_results/{test_id}",
        ("test_id",),
        "results",
        "List results for a test.",
    ),
    list_read(
        "testrail_list_results_for_case",
        "get_results_for_case/{run_id}/{case_id}",
        ("run_id", "case_id"),
        "results",
        "List results for a run/case pair.",
    ),
    list_read(
        "testrail_list_results_for_run",
        "get_results_for_run/{run_id}",
        ("run_id",),
        "results",
        "List results for a run.",
    ),
    mutation(
        "testrail_add_result",
        "add_result/{test_id}",
        ("test_id",),
        "Add a result to a test.",
        upload=True,
    ),
    mutation(
        "testrail_add_result_for_case",
        "add_result_for_case/{run_id}/{case_id}",
        ("run_id", "case_id"),
        "Add a result to a run/case pair.",
        upload=True,
    ),
    mutation(
        "testrail_add_results",
        "add_results/{run_id}",
        ("run_id",),
        "Bulk add results by test ID.",
        upload=True,
    ),
    mutation(
        "testrail_add_results_for_cases",
        "add_results_for_cases/{run_id}",
        ("run_id",),
        "Bulk add results by case ID.",
        upload=True,
    ),
]
