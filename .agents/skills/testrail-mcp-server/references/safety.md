# Safety Reference

- Server configuration is loaded only from the MCP server root `.env`.
- TLS verification defaults to true. Treat `TESTRAIL_TLS_VERIFY=false` as a visible warning.
- Mutations require `TESTRAIL_ALLOW_MUTATIONS=true`, `confirm=true`, and `dry_run=false`.
- Result, attachment, and TRCLI uploads also require `TESTRAIL_ALLOW_UPLOADS=true`.
- If `TESTRAIL_ALLOWED_PROJECT_IDS` is set, mutation calls must include an allowed `project_id`.
- Destructive calls require exact IDs and a non-empty `reason`.
- Attachment uploads must read only files under `TESTRAIL_ATTACHMENT_ROOT` and within `TESTRAIL_MAX_ATTACHMENT_BYTES`.
- Do not print secrets, `.env`, raw request bodies, raw response bodies, generated reports, or attachments.
- Do not run report producers, browser automation, Jenkins, CI, Sauce Labs, or arbitrary shell commands.
