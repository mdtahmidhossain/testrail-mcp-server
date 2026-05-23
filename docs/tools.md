# Tools

Common output shapes:

- Read list: `{ ok, endpoint, items, pagination, raw_pages? }`
- Read one: `{ ok, endpoint, result }`
- Mutation dry-run: `{ ok, executed: false, dry_run: true, preflight, blocked_reasons }`
- Mutation executed: `{ ok, executed: true, result }`
- Unsupported: `{ ok: false, unsupported: true, tool, message }`

Common gates:

- `write`: `TESTRAIL_ALLOW_MUTATIONS=true`, `confirm=true`, `dry_run=false`, exact IDs, allowlisted `project_id` when configured.
- `upload`: all write gates plus `TESTRAIL_ALLOW_UPLOADS=true`.
- `destructive`: all write gates plus non-empty `reason`.
- `attachment upload`: upload gates plus `TESTRAIL_ATTACHMENT_ROOT` and `TESTRAIL_MAX_ATTACHMENT_BYTES`.

## Connection

| Tool | Class | Required inputs | Gates | Endpoint | Output | Limitations |
| --- | --- | --- | --- | --- | --- | --- |
| `testrail_ping` | read | none | none | `get_projects` | read one | Calls a minimal API read. |
| `testrail_connection_status` | read | none | none | none | read one | Local redacted config only. |
| `testrail_get_instance_info` | read | none | none | none | read one | Local API base metadata only. |
| `testrail_get_api_capabilities` | read | none | none | none | read one | Reports server implementation, not live TestRail version probing. |

## Projects

| Tool | Class | Required inputs | Gates | Endpoint | Output | Limitations |
| --- | --- | --- | --- | --- | --- | --- |
| `testrail_list_projects` | read | none | none | `get_projects` | read list | Bounded by page config. |
| `testrail_get_project` | read | `project_id` | none | `get_project/{project_id}` | read one | Exact ID required. |
| `testrail_search_projects` | read | `query` | none | `get_projects` | read list | Local substring filter on bounded fetch. |
| `testrail_add_project` | write | `payload` | write | `add_project` | mutation | Blocked by allowlist if allowlist is set and no `project_id` can be supplied. |
| `testrail_update_project` | write | `project_id`, `payload` | write | `update_project/{project_id}` | mutation | Exact ID required. |
| `testrail_delete_project` | destructive | `project_id`, `reason` | destructive | `delete_project/{project_id}` | mutation | Exact ID required. |

## Suites

| Tool | Class | Required inputs | Gates | Endpoint | Output | Limitations |
| --- | --- | --- | --- | --- | --- | --- |
| `testrail_list_suites` | read | `project_id` | none | `get_suites/{project_id}` | read list | Bounded by page config. |
| `testrail_get_suite` | read | `suite_id` | none | `get_suite/{suite_id}` | read one | Exact ID required. |
| `testrail_add_suite` | write | `project_id`, `payload` | write | `add_suite/{project_id}` | mutation | Exact project ID required. |
| `testrail_update_suite` | write | `suite_id`, `payload` | write | `update_suite/{suite_id}` | mutation | Include `project_id` when allowlist is configured. |
| `testrail_delete_suite` | destructive | `suite_id`, `reason` | destructive | `delete_suite/{suite_id}` | mutation | Include `project_id` when allowlist is configured. |

## Sections

| Tool | Class | Required inputs | Gates | Endpoint | Output | Limitations |
| --- | --- | --- | --- | --- | --- | --- |
| `testrail_list_sections` | read | `project_id` | none | `get_sections/{project_id}` | read list | Optional `suite_id`. |
| `testrail_get_section` | read | `section_id` | none | `get_section/{section_id}` | read one | Exact ID required. |
| `testrail_add_section` | write | `project_id`, `payload` | write | `add_section/{project_id}` | mutation | Exact project ID required. |
| `testrail_update_section` | write | `section_id`, `payload` | write | `update_section/{section_id}` | mutation | Include `project_id` when allowlist is configured. |
| `testrail_move_section` | write | `section_id`, `payload` | write | `move_section/{section_id}` | mutation | Include `project_id` when allowlist is configured. |
| `testrail_delete_section` | destructive | `section_id`, `reason` | destructive | `delete_section/{section_id}` | mutation | Include `project_id` when allowlist is configured. |

## Cases And Shared Steps

| Tool | Class | Required inputs | Gates | Endpoint | Output | Limitations |
| --- | --- | --- | --- | --- | --- | --- |
| `testrail_list_cases` | read | `project_id` | none | `get_cases/{project_id}` | read list | Optional `suite_id`, `section_id`, and filters. |
| `testrail_get_case` | read | `case_id` | none | `get_case/{case_id}` | read one | Exact ID required. |
| `testrail_search_cases` | read | `project_id`, `query` | none | `get_cases/{project_id}` | read list | Local title/refs filter on bounded fetch. |
| `testrail_get_case_history` | read | none | none | unsupported | unsupported | Version-dependent; not implemented. |
| `testrail_add_case` | write | `section_id`, `payload` | write | `add_case/{section_id}` | mutation | Include `project_id` when allowlist is configured. |
| `testrail_update_case` | write | `case_id`, `payload` | write | `update_case/{case_id}` | mutation | Include `project_id` when allowlist is configured. |
| `testrail_update_cases` | write | `suite_id`, `payload` | write | `update_cases/{suite_id}` | mutation | Bulk update; include `project_id` when allowlist is configured. |
| `testrail_copy_case` | read | none | none | unsupported | unsupported | Single-case copy endpoint not implemented. |
| `testrail_move_case` | read | none | none | unsupported | unsupported | Single-case move endpoint not implemented. |
| `testrail_delete_case` | destructive | `case_id`, `reason` | destructive | `delete_case/{case_id}` | mutation | Include `project_id` when allowlist is configured. |
| `testrail_get_shared_step` | read | none | none | unsupported | unsupported | Version-dependent; not implemented. |
| `testrail_list_shared_steps` | read | none | none | unsupported | unsupported | Version-dependent; not implemented. |
| `testrail_add_shared_step` | read | none | none | unsupported | unsupported | Version-dependent; not implemented. |
| `testrail_update_shared_step` | read | none | none | unsupported | unsupported | Version-dependent; not implemented. |
| `testrail_delete_shared_step` | read | none | none | unsupported | unsupported | Version-dependent; not implemented. |

## Runs And Tests

| Tool | Class | Required inputs | Gates | Endpoint | Output | Limitations |
| --- | --- | --- | --- | --- | --- | --- |
| `testrail_list_runs` | read | `project_id` | none | `get_runs/{project_id}` | read list | Bounded by page config. |
| `testrail_get_run` | read | `run_id` | none | `get_run/{run_id}` | read one | Exact ID required. |
| `testrail_add_run` | write | `project_id`, `payload` | write | `add_run/{project_id}` | mutation | Exact project ID required. |
| `testrail_update_run` | write | `run_id`, `payload` | write | `update_run/{run_id}` | mutation | Include `project_id` when allowlist is configured. |
| `testrail_close_run` | write | `run_id` | write | `close_run/{run_id}` | mutation | Include `project_id` when allowlist is configured. |
| `testrail_delete_run` | destructive | `run_id`, `reason` | destructive | `delete_run/{run_id}` | mutation | Include `project_id` when allowlist is configured. |
| `testrail_list_tests` | read | `run_id` | none | `get_tests/{run_id}` | read list | Bounded by page config. |
| `testrail_get_test` | read | `test_id` | none | `get_test/{test_id}` | read one | Exact ID required. |

## Results

| Tool | Class | Required inputs | Gates | Endpoint | Output | Limitations |
| --- | --- | --- | --- | --- | --- | --- |
| `testrail_get_result` | read | `result_id` | none | `get_result/{result_id}` | read one | Exact ID required. |
| `testrail_list_results` | read | `test_id` | none | `get_results/{test_id}` | read list | Bounded by page config. |
| `testrail_list_results_for_case` | read | `run_id`, `case_id` | none | `get_results_for_case/{run_id}/{case_id}` | read list | Exact IDs required. |
| `testrail_list_results_for_run` | read | `run_id` | none | `get_results_for_run/{run_id}` | read list | Bounded by page config. |
| `testrail_add_result` | upload | `test_id`, `payload` | upload | `add_result/{test_id}` | mutation | Result upload gate required. |
| `testrail_add_result_for_case` | upload | `run_id`, `case_id`, `payload` | upload | `add_result_for_case/{run_id}/{case_id}` | mutation | Result upload gate required. |
| `testrail_add_results` | upload | `run_id`, `payload` | upload | `add_results/{run_id}` | mutation | Bulk result upload gate required. |
| `testrail_add_results_for_cases` | upload | `run_id`, `payload` | upload | `add_results_for_cases/{run_id}` | mutation | Bulk result upload gate required. |

## Plans And Milestones

| Tool | Class | Required inputs | Gates | Endpoint | Output | Limitations |
| --- | --- | --- | --- | --- | --- | --- |
| `testrail_list_plans` | read | `project_id` | none | `get_plans/{project_id}` | read list | Bounded by page config. |
| `testrail_get_plan` | read | `plan_id` | none | `get_plan/{plan_id}` | read one | Exact ID required. |
| `testrail_add_plan` | write | `project_id`, `payload` | write | `add_plan/{project_id}` | mutation | Exact project ID required. |
| `testrail_update_plan` | write | `plan_id`, `payload` | write | `update_plan/{plan_id}` | mutation | Include `project_id` when allowlist is configured. |
| `testrail_close_plan` | write | `plan_id` | write | `close_plan/{plan_id}` | mutation | Include `project_id` when allowlist is configured. |
| `testrail_delete_plan` | destructive | `plan_id`, `reason` | destructive | `delete_plan/{plan_id}` | mutation | Include `project_id` when allowlist is configured. |
| `testrail_add_plan_entry` | write | `plan_id`, `payload` | write | `add_plan_entry/{plan_id}` | mutation | Include `project_id` when allowlist is configured. |
| `testrail_update_plan_entry` | write | `plan_id`, `entry_id`, `payload` | write | `update_plan_entry/{plan_id}/{entry_id}` | mutation | Include `project_id` when allowlist is configured. |
| `testrail_delete_plan_entry` | destructive | `plan_id`, `entry_id`, `reason` | destructive | `delete_plan_entry/{plan_id}/{entry_id}` | mutation | Include `project_id` when allowlist is configured. |
| `testrail_list_milestones` | read | `project_id` | none | `get_milestones/{project_id}` | read list | Bounded by page config. |
| `testrail_get_milestone` | read | `milestone_id` | none | `get_milestone/{milestone_id}` | read one | Exact ID required. |
| `testrail_add_milestone` | write | `project_id`, `payload` | write | `add_milestone/{project_id}` | mutation | Exact project ID required. |
| `testrail_update_milestone` | write | `milestone_id`, `payload` | write | `update_milestone/{milestone_id}` | mutation | Include `project_id` when allowlist is configured. |
| `testrail_delete_milestone` | destructive | `milestone_id`, `reason` | destructive | `delete_milestone/{milestone_id}` | mutation | Include `project_id` when allowlist is configured. |

## Metadata And Users

| Tool | Class | Required inputs | Gates | Endpoint | Output | Limitations |
| --- | --- | --- | --- | --- | --- | --- |
| `testrail_list_statuses` | read | none | none | `get_statuses` | read one/list | Shape depends on TestRail response. |
| `testrail_list_priorities` | read | none | none | `get_priorities` | read one/list | Shape depends on TestRail response. |
| `testrail_list_case_types` | read | none | none | `get_case_types` | read one/list | Shape depends on TestRail response. |
| `testrail_list_case_fields` | read | none | none | `get_case_fields` | read one/list | Shape depends on TestRail response. |
| `testrail_list_result_fields` | read | none | none | `get_result_fields` | read one/list | Shape depends on TestRail response. |
| `testrail_list_config_groups` | read | `project_id` | none | `get_configs/{project_id}` | read list | TestRail returns grouped configs. |
| `testrail_list_configs` | read | `project_id` | none | `get_configs/{project_id}` | read list | Optional local `config_group_id` parameter is passed through. |
| `testrail_list_templates` | read | `project_id` | none | `get_templates/{project_id}` | read list | Version-dependent availability. |
| `testrail_list_case_statuses` | read | none | none | unsupported | unsupported | Not in requested stable metadata set. |
| `testrail_list_users` | read | none | none | `get_users` or `get_users/{project_id}` | read list | Project ID may be needed for non-admins. |
| `testrail_get_user` | read | `user_id` | none | `get_user/{user_id}` | read one | Exact ID required. |
| `testrail_find_user_by_email` | read | `email` | none | `get_users` or `get_users/{project_id}` | read list | Local exact email filter. |

## Attachments And Reports

| Tool | Class | Required inputs | Gates | Endpoint | Output | Limitations |
| --- | --- | --- | --- | --- | --- | --- |
| `testrail_list_attachments_for_case` | read | `case_id` | none | `get_attachments_for_case/{case_id}` | read list | Version-dependent availability. |
| `testrail_list_attachments_for_run` | read | `run_id` | none | `get_attachments_for_run/{run_id}` | read list | Version-dependent availability. |
| `testrail_list_attachments_for_result` | read | `result_id` | none | `get_attachments_for_result/{result_id}` | read list | Version-dependent availability. |
| `testrail_get_attachment_metadata` | read | none | none | unsupported | unsupported | No stable metadata-only endpoint verified. |
| `testrail_download_attachment` | read | `attachment_id` | none | `get_attachment/{attachment_id}` | read one | Returns base64 only within configured max bytes. |
| `testrail_add_attachment_to_case` | upload | `case_id`, `file_path` | attachment upload | `add_attachment_to_case/{case_id}` | mutation | File must be inside attachment root. |
| `testrail_add_attachment_to_run` | upload | `run_id`, `file_path` | attachment upload | `add_attachment_to_run/{run_id}` | mutation | File must be inside attachment root. |
| `testrail_add_attachment_to_result` | upload | `result_id`, `file_path` | attachment upload | `add_attachment_to_result/{result_id}` | mutation | File must be inside attachment root. |
| `testrail_delete_attachment` | destructive | `attachment_id`, `reason` | destructive | `delete_attachment/{attachment_id}` | mutation | Include `project_id` when allowlist is configured. |
| `testrail_list_reports` | read | `project_id` | none | `get_reports/{project_id}` | read list | Version-dependent availability. |
| `testrail_get_report` | read | none | none | unsupported | unsupported | No stable `get_report` endpoint verified. |
| `testrail_run_report` | write | `report_template_id` | write | `run_report/{report_template_id}` | mutation | Safety-gated because it triggers report generation. |

## TRCLI Bridge

| Tool | Class | Required inputs | Gates | Endpoint | Output | Limitations |
| --- | --- | --- | --- | --- | --- | --- |
| `testrail_trcli_detect` | read | none | none | local detection | read one | Does not run uploads. |
| `testrail_trcli_validate_report` | read | `report_path` | none | local validation | read one | Report path must be inside server root. |
| `testrail_trcli_preview_upload` | read | `report_path` | none | local validation | read one | Redacted argv only; no execution. |
| `testrail_trcli_build_upload_command` | read | `report_path` | none | local command build | read one | Redacted argv only; no execution. |
| `testrail_trcli_upload_results` | upload | `report_path` | upload | fixed TRCLI argv | mutation | No shell; never runs report producers; gates required for execution. |
