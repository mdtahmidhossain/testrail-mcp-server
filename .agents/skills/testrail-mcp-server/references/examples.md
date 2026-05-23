# Examples

Read a project safely:

1. Call `testrail_connection_status`.
2. Call `testrail_get_project` with exact `project_id`.
3. Call list tools for milestones, runs, plans, and statuses.

Preview a mutation:

1. Fetch the target entity by exact ID.
2. Call the update/delete tool with `dry_run=true`.
3. Review the preflight response.
4. Execute only when the operator explicitly requests execution and provides `confirm=true`, `dry_run=false`, and any required `reason`.

Preview a TRCLI upload:

1. Call `testrail_trcli_validate_report`.
2. Call `testrail_trcli_preview_upload`.
3. Do not call `testrail_trcli_upload_results` unless upload and mutation gates pass.
