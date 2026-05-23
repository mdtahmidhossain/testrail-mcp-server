# TestRail MCP Server

Use read-only TestRail tools first.

Do not expose secrets, print `.env`, or include API keys, passwords, tokens, cookies, request dumps, response dumps, attachments, or generated reports in chat.

Use exact TestRail IDs for writes. Do not use ambiguous names for mutation targets.

The server reads TestRail settings only from the MCP server root `.env`. If connection tools fail because `.env` is missing, ask the operator to create it from `.env.example`; do not search parent directories.

Never run live writes, result uploads, attachment uploads, TRCLI uploads, report execution, Jenkins calls, browser automation, or CI-triggering commands unless the operator explicitly asks for that exact action and all safety gates pass:

- `TESTRAIL_ALLOW_MUTATIONS=true`
- `TESTRAIL_ALLOW_UPLOADS=true` for result/attachment/TRCLI uploads
- exact target IDs
- `confirm=true`
- `dry_run=false`
- destructive operations include a non-empty `reason`

For uploads, preview first with `testrail_trcli_preview_upload` or the relevant dry-run API tool.

For code changes, run targeted tests before reporting done and state what remains unverified.
