# API Coverage

## Client Choice

This project implements a small direct HTTP client with `httpx`.

Reason:

- Local `testrail-api/python/3.x/testrail.py` is a generic single-file binding with Basic Auth and `index.php?/api/v2/` path construction, but it lacks endpoint wrappers, timeouts, pagination helpers, redaction, structured errors, safety gates, package metadata, and tests.
- TRCLI has proven parser/upload behavior but is CLI-oriented and can prompt, log, exit, and mutate live TestRail data. Runtime coupling would be fragile.

Concepts reused: TestRail API path construction, Basic Auth, JSON POSTs, and multipart attachment uploads.

## Implemented Endpoint Patterns

- Projects: `get_projects`, `get_project/{project_id}`, `add_project`, `update_project/{project_id}`, `delete_project/{project_id}`
- Suites: `get_suites/{project_id}`, `get_suite/{suite_id}`, `add_suite/{project_id}`, `update_suite/{suite_id}`, `delete_suite/{suite_id}`
- Sections: `get_sections/{project_id}`, `get_section/{section_id}`, `add_section/{project_id}`, `update_section/{section_id}`, `move_section/{section_id}`, `delete_section/{section_id}`
- Cases: `get_cases/{project_id}`, `get_case/{case_id}`, `add_case/{section_id}`, `update_case/{case_id}`, `update_cases/{suite_id}`, `delete_case/{case_id}`
- Runs: `get_runs/{project_id}`, `get_run/{run_id}`, `add_run/{project_id}`, `update_run/{run_id}`, `close_run/{run_id}`, `delete_run/{run_id}`
- Tests: `get_tests/{run_id}`, `get_test/{test_id}`
- Results: `get_result/{result_id}`, `get_results/{test_id}`, `get_results_for_case/{run_id}/{case_id}`, `get_results_for_run/{run_id}`, `add_result/{test_id}`, `add_result_for_case/{run_id}/{case_id}`, `add_results/{run_id}`, `add_results_for_cases/{run_id}`
- Plans: `get_plans/{project_id}`, `get_plan/{plan_id}`, `add_plan/{project_id}`, `update_plan/{plan_id}`, `close_plan/{plan_id}`, `delete_plan/{plan_id}`, `add_plan_entry/{plan_id}`, `update_plan_entry/{plan_id}/{entry_id}`, `delete_plan_entry/{plan_id}/{entry_id}`
- Milestones: `get_milestones/{project_id}`, `get_milestone/{milestone_id}`, `add_milestone/{project_id}`, `update_milestone/{milestone_id}`, `delete_milestone/{milestone_id}`
- Metadata: `get_statuses`, `get_priorities`, `get_case_types`, `get_case_fields`, `get_result_fields`, `get_configs/{project_id}`, `get_templates/{project_id}`
- Users: `get_users`, `get_users/{project_id}`, `get_user/{user_id}`
- Attachments: `get_attachments_for_case/{case_id}`, `get_attachments_for_run/{run_id}`, `get_attachments_for_result/{result_id}`, `get_attachment/{attachment_id}`, `add_attachment_to_case/{case_id}`, `add_attachment_to_run/{run_id}`, `add_attachment_to_result/{result_id}`, `delete_attachment/{attachment_id}`
- Reports: `get_reports/{project_id}`, `run_report/{report_template_id}`

## Tool-Level Helpers

- Search tools fetch bounded pages and filter locally.
- Pagination handles both older array responses and newer object responses with collection keys and `_links.next`.
- `run_report` is safety-gated even though TestRail exposes it as a GET-style endpoint because it can trigger report generation.

## Unsupported Or Version-Dependent

The server returns explicit unsupported responses for:

- `testrail_get_case_history`
- `testrail_copy_case`
- `testrail_move_case`
- shared step tools
- `testrail_get_attachment_metadata`
- `testrail_get_report`
- `testrail_list_case_statuses`

These are not faked because endpoint names and availability vary by TestRail version or were not verified in the stable API surface used for this implementation.
