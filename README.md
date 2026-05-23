# TestRail MCP Server

Python MCP server for the TestRail API v2. It exposes read tools for projects, suites, sections, cases, runs, tests, results, plans, milestones, metadata, users, attachments, reports, and a conservative TRCLI bridge.

Live TestRail writes and uploads are blocked by default. Do not point this at production unless you understand the safety gates.

## Python Setup

This project targets Python 3.14.x through pyenv.

```bash
cd testrail-mcp-server
pyenv local venv3145
python -V
python -m pip install --upgrade pip setuptools wheel
python -m pip install -e ".[dev]"
```

Verified local setup used Python `3.14.5` and pyenv virtualenv `venv3145`.

## Environment

The server reads only this file:

```text
testrail-mcp-server/.env
```

It does not search parent directories.

```bash
cp .env.example .env
```

Required values:

```text
TESTRAIL_URL=https://example.testrail.io
TESTRAIL_USERNAME=user@example.com
TESTRAIL_API_KEY=change-me
```

Aliases are accepted for URL, username, and token/password. API key/token is preferred over password. TLS verification defaults to true.

Never commit `.env`.

## Run

```bash
python -m testrail_mcp_server
```

The server uses stdio transport.

## Codex CLI

Copy `.codex/config.toml.example` into `~/.codex/config.toml` or a trusted project config and replace the absolute path.

Verify in Codex with:

```text
/mcp
/status
```

The repo includes `.agents/skills/testrail-mcp-server/SKILL.md` for Codex. See `docs/codex.md`.

## Gemini CLI

Install or link the local extension:

```bash
gemini extensions install ./gemini-extension
gemini extensions list
gemini mcp list
```

If your Gemini version copies local extensions so `cwd: "../"` no longer points to this project root, configure the MCP server with an absolute `cwd`. See `docs/gemini.md`.

## Antigravity

The migration note is MCP-first: reuse the same stdio server command and an absolute `cwd` in Antigravity MCP config. See `docs/antigravity.md`.

## Tool Categories

- Connection/status
- Projects, suites, sections, cases, shared-step placeholders
- Runs, tests, results
- Plans and milestones
- Metadata and users
- Attachments and reports
- TRCLI bridge

See `docs/tools.md` for every tool, classification, endpoint, gates, output shape, and limitations.

## Safety Model

Writes require:

- `TESTRAIL_ALLOW_MUTATIONS=true`
- exact target IDs
- `confirm=true`
- `dry_run=false`
- allowed `project_id` when `TESTRAIL_ALLOWED_PROJECT_IDS` is set

Uploads also require:

- `TESTRAIL_ALLOW_UPLOADS=true`

Destructive tools also require:

- non-empty `reason`

Attachment uploads are restricted to `TESTRAIL_ATTACHMENT_ROOT` and `TESTRAIL_MAX_ATTACHMENT_BYTES`.

There is no arbitrary shell tool, raw write API escape hatch, browser automation, Jenkins/CI/Sauce Labs execution, or report producer execution.

## TRCLI Bridge

The bridge supports:

- TRCLI detection
- local XML/JSON report shape validation
- redacted upload command preview/build
- gated upload execution through a fixed argv, no shell

It does not run framework sample commands or regenerate checked-in reports.

## Tests

Tests use mocked TestRail API responses only.

```bash
python -m pytest
python -m ruff check .
python -m ruff format --check .
python -m mypy src
```

## Limitations

- No live TestRail validation was performed.
- Some TestRail endpoints vary by version and return explicit unsupported responses.
- Shared steps, case history, single-case copy/move, metadata-only attachment lookup, and `get_report` are not implemented.
- The Gemini extension relative `cwd` may need an absolute replacement depending on install mode.
