# Codex Setup

## Install

From `testrail-mcp-server`:

```bash
pyenv local venv3145
python -m pip install -e ".[dev]"
cp .env.example .env
```

Edit `.env` with placeholders replaced by your safe TestRail target values. Do not commit `.env`.

## Configure MCP

Option A: copy `.codex/config.toml.example` into `~/.codex/config.toml` or a trusted project `.codex/config.toml`, then replace:

```text
/ABSOLUTE/PATH/TO/testrail-mcp-server
```

Option B: use the CLI:

```bash
codex mcp add testrail -- pyenv exec python -m testrail_mcp_server
```

If using `codex mcp add`, ensure the generated config has `cwd` set to the absolute `testrail-mcp-server` path so the server reads the correct `.env`.

## Verify

In Codex TUI:

- `/mcp` to inspect the TestRail server and tools.
- `/status` to confirm model, context, sandbox, approvals, and writable roots.
- `/model` to switch model if needed.
- `/permissions` and `/approve` to inspect or approve actions.
- `/raw` when exact tool payload inspection is needed; avoid secrets.
- `/agent` to inspect subagents during read-heavy work.

## Skill

The repo includes `.agents/skills/testrail-mcp-server/SKILL.md`.

Use it when operating this MCP server. It instructs Codex to use read-only tools first, preview uploads, avoid secrets, and require gates for writes.

## Plugin Note

Current Codex docs describe plugins as the reusable packaging layer for bundled skills and integrations. This repository does not create a plugin manifest because the requested deliverable is a local MCP server with a repo-local skill and config example. If this server is later distributed across projects, package the `.agents` skill and MCP config as a Codex plugin.

## Recommended Permissions

For routine TestRail investigation:

- keep filesystem/network permissions narrow;
- keep tool approval prompting enabled;
- use MCP read tools first.

For writes/uploads:

- require explicit operator request;
- set `.env` gates intentionally;
- use dry-run/preflight first;
- execute only with exact IDs, `confirm=true`, and `dry_run=false`.
