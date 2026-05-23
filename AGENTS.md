# AGENTS.md

This is an independent Python MCP server for TestRail. It is not part of the sibling `trcli/`, `testrail-api/`, `automation-frameworks-integration/`, or `testrail-custom/` repositories.

## Safety

- Do not run live TestRail writes, uploads, report execution, attachment uploads, TRCLI uploads, E2E tests, Jenkins calls, browser automation, or CI-triggering commands unless the user explicitly approves the exact action.
- Tests must use mocked TestRail API responses.
- Never print `.env`, API keys, passwords, tokens, cookies, request dumps, response dumps, attachments, or generated reports.
- Preserve placeholders. Do not add real TestRail URLs, users, API keys, tokens, passwords, CI credentials, browser credentials, proxy auth, or Sauce Labs credentials.
- TLS verification must default to true.

## Project Rules

- Load TestRail configuration only from this project root's `.env`.
- Do not traverse upward for `.env`.
- Keep writes and uploads gated by `.env` flags, `confirm=true`, and `dry_run=false`.
- Require exact IDs for mutations.
- Keep attachment uploads restricted to `TESTRAIL_ATTACHMENT_ROOT` and `TESTRAIL_MAX_ATTACHMENT_BYTES`.
- Keep the TRCLI bridge conservative: preview and validate first, no shell, no report producers, no upload execution unless gates pass.

## Verification

Use targeted local checks from this directory:

```bash
python -m pytest
python -m ruff check .
python -m ruff format --check .
python -m mypy src
```

Do not run root-level workspace checks.
