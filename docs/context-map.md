# Context Map

## Workspace Instructions

- `AGENTS.md`: read fully. Workspace has four independent TestRail-related repos and no shared root build/test command. New `testrail-mcp-server` is a sibling independent project.
- `trcli/AGENTS.md`: read fully. TRCLI entry is `trcli/cli.py`; commands live in `trcli/commands/`; readers parse reports; `trcli/api/` handles API operations and uploads. Do not run E2E tests or casual `trcli` commands.
- `testrail-api/AGENTS.md`: read fully. Bindings are compact multi-language API v2 clients; Python has 2.x and 3.x single-file bindings; beta binding differences must be preserved if touched.
- `automation-frameworks-integration/AGENTS.md`: read fully. Samples are independent and mostly generate reports for `trcli parse_junit` or `parse_robot`; do not regenerate fixtures or run sample E2E commands.
- `testrail-custom/AGENTS.md`: read fully. Examples are independent TestRail customization scripts/plugins; do not run live TestRail/Jenkins/browser/API scripts.

## Local Discovery

- Phase 1 find command returned no existing local skills, MCP servers, Gemini extensions, or similarly named MCP files in the current workspace before creating this project.

## External/Tooling Discovery

- Codex CLI 0.133.0 supports MCP management, plugins, skills, subagents, goals, and feature flags.
- Gemini CLI 0.42.0 supports extensions, skills, and MCP management. Current generated extension templates use `gemini-extension.json` with `name`, `version`, and optional `mcpServers`; MCP server args may use `${extensionPath}`.

## API Binding Decision Evidence

- Local `testrail-api/python/3.x/testrail.py` was mapped by subagent as a generic transport wrapper, not a robust reusable MCP backend.
- The new server should implement its own direct `httpx` client with explicit timeouts, TLS defaults, pagination, redaction, and safety gates.

## New Server Files

- `src/testrail_mcp_server/config.py`: root-only `.env` loader and config validator.
- `src/testrail_mcp_server/client.py`: direct TestRail API v2 HTTP client.
- `src/testrail_mcp_server/server.py`: FastMCP registration, tool execution, resources, prompts, and TRCLI bridge handlers.
- `src/testrail_mcp_server/schemas.py`: tool spec metadata and parameter helpers.
- `src/testrail_mcp_server/tools/*.py`: grouped TestRail tool specs.
- `src/testrail_mcp_server/safety.py`: mutation/upload/destructive gates and attachment path checks.
- `src/testrail_mcp_server/pagination.py`: limit/offset pagination helper.
- `src/testrail_mcp_server/redact.py`: secret redaction helpers.
- `src/testrail_mcp_server/serialize.py`: JSON-safe and compact output helpers.
- `tests/`: mocked config, client, pagination, safety, serialization, tool, and TRCLI bridge coverage.
- `.agents/skills/testrail-mcp-server/`: Codex skill and references.
- `gemini-extension/`: Gemini CLI extension manifest and `GEMINI.md`.
- `.codex/config.toml.example`: Codex MCP config example.

## Files Read Fully By Main Agent

- `/Users/mth/Documents/Project/python/testrail/AGENTS.md`
- `/Users/mth/Documents/Project/python/testrail/trcli/AGENTS.md`
- `/Users/mth/Documents/Project/python/testrail/testrail-api/AGENTS.md`
- `/Users/mth/Documents/Project/python/testrail/automation-frameworks-integration/AGENTS.md`
- `/Users/mth/Documents/Project/python/testrail/testrail-custom/AGENTS.md`
- `/Users/mth/.codex/skills/.system/skill-creator/SKILL.md`

## Verification Evidence

- Python version: `3.14.5`
- pyenv local: `venv3145`
- Tool specs: 95 total, with 57 read, 21 write, 9 destructive, and 8 upload classifications.
- Unsupported tools are explicit and documented rather than faked.
