---
name: testrail-mcp-server
description: Use when building, testing, or operating the local TestRail MCP server; when using TestRail API v2, TRCLI, TestRail projects, suites, sections, cases, runs, plans, milestones, results, attachments, reports, or automation result uploads through MCP.
---

# TestRail MCP Server

Prefer read-only tools first. Use exact IDs for writes and avoid ambiguous names for mutation targets.

Never expose secrets. Do not print `.env`, API keys, passwords, tokens, cookies, request dumps, response dumps, attachments, or generated reports.

Check that `.env` exists in the MCP server root when connection tools fail, but do not print its contents and do not search parent directories.

Use MCP tools rather than ad-hoc scripts for TestRail operations. For uploads, preview first.

Do not run live writes, uploads, TRCLI uploads, report execution, Jenkins calls, browser automation, or CI-triggering commands unless the operator explicitly asks for the exact action and all gates pass:

- `TESTRAIL_ALLOW_MUTATIONS=true`
- `TESTRAIL_ALLOW_UPLOADS=true` for result, attachment, and TRCLI uploads
- exact target IDs
- `confirm=true`
- `dry_run=false`
- destructive operations include a non-empty `reason`

For destructive operations, fetch current state first when practical, then use dry-run mode before execution.

For code changes, run targeted tests before reporting done. Always report what was checked and what remains unverified.

Read references only as needed:

- `references/safety.md` for safety gates and secret handling.
- `references/tools.md` for tool groups and output patterns.
- `references/examples.md` for common read-only and dry-run workflows.
- `references/trcli.md` for TRCLI bridge behavior.
