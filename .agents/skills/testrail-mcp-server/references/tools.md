# Tools Reference

Use connection/status tools before high-risk workflows:

- `testrail_connection_status`
- `testrail_ping`
- `testrail_get_api_capabilities`

Read groups:

- Projects, suites, sections, cases, runs, tests, results, plans, milestones, users, metadata, attachments, and reports.

Write groups:

- Add/update/close/delete tools for supported TestRail entities.
- Writes default to dry-run behavior unless explicit gates pass.

Upload groups:

- Result tools: `testrail_add_result*`
- Attachment tools: `testrail_add_attachment_*`
- TRCLI tool: `testrail_trcli_upload_results`

Unsupported tools return an explicit unsupported response instead of faking behavior.

Pagination outputs include `limit`, `offset`, `count`, `next_offset`, `truncated`, and `pages`.
