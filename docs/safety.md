# Safety Model

## Defaults

- No live write or upload runs by default.
- Read tools can call TestRail when configured.
- Mutation tools return dry-run/preflight responses unless all gates pass.
- TLS verification defaults to true.

## Configuration

The server reads only:

```text
./testrail-mcp-server/.env
```

It does not traverse upward and does not print `.env`.

Required:

- `TESTRAIL_URL` or `TESTRAIL_BASE_URL`
- `TESTRAIL_USERNAME`, `TESTRAIL_USER`, or `TESTRAIL_EMAIL`
- `TESTRAIL_API_KEY`, `TESTRAIL_TOKEN`, or fallback `TESTRAIL_PASSWORD`

API key/token is preferred over password.

## Secret Redaction

The server redacts known secrets and secret-like fields from tool outputs, API error messages, and TRCLI output snippets. It does not dump raw request or response bodies by default.

## Mutation Gates

Every write, upload, or destructive tool requires:

- `TESTRAIL_ALLOW_MUTATIONS=true`
- `confirm=true`
- `dry_run=false`
- exact target IDs
- `project_id` in `TESTRAIL_ALLOWED_PROJECT_IDS` when the allowlist is configured

Destructive tools also require a non-empty `reason`.

## Upload Gates

Result uploads, attachment uploads, and TRCLI uploads additionally require:

- `TESTRAIL_ALLOW_UPLOADS=true`

Attachment uploads require:

- `TESTRAIL_ATTACHMENT_ROOT`
- local file path inside that root
- file size no larger than `TESTRAIL_MAX_ATTACHMENT_BYTES`

## Explicit Non-Features

- No arbitrary shell tool.
- No raw write API escape hatch.
- No browser automation.
- No Jenkins, CI, or Sauce Labs calls.
- No report producer execution.
- No destructive bulk delete helper.
- No parent `.env` discovery.
