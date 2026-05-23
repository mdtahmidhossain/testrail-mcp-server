# Research

Research date: 2026-05-24.

## Local Discovery

Command used:

```bash
find . \( -name SKILL.md -o -path "*/skills/*" -o -path "*/.agents/skills/*" -o -path "*/.claude/skills/*" -o -name gemini-extension.json -o -name GEMINI.md -o -path "*/codex-skill/*" -o -path "*/gemini-extension/*" -o -iname "*mcp*" \) -print
```

Result before creating this project: no matching local skill, Gemini extension, Codex skill, or MCP files were found in the workspace.

## Public TestRail MCP Servers

Checked public repositories:

| Repository | Language | License observed | Notes |
| --- | --- | --- | --- |
| `bun913/mcp-testrail` | TypeScript | MIT | Broad tool categories and Claude skill examples. Useful taxonomy; live E2E-oriented skill material is not a safety model. |
| `sker65/testrail-mcp` | Python | MIT | FastMCP-based Python server. Smaller coverage. Confirms Python/FastMCP feasibility. |
| `TenBarrel6/testrail-mcp` | JavaScript | MIT | Broad tool claims including metadata, attachments, and users. |
| `samuelvinay91/testrail-mcp` | JS/TS | MIT-style file | Expansive claims and setup scripts. No code reused. |
| `uarlouski/testrail-mcp-server` | TypeScript | Apache-2.0 | Strong typed schema ideas, shared steps, attachments, metadata; raw-output-to-file pattern intentionally not reused. |
| `denys-ispaniuk/testrail-mcp` | JavaScript | MIT | Cursor-oriented 40+ method server. |
| `inconcept/testrail-mcp` | TypeScript | MIT | Node 20/pnpm, `mcp-framework`. |
| `Derrbal/testrail-mcp` | TypeScript | Package says MIT; license file not verified | Attachment/screenshot handling ideas. License needs verification before code reuse. |

Additional public servers found:

- `janainarocha/testrail-mcp-server`: TypeScript, MIT, large tool count and confirmation-string delete safety.
- `moneyforward/mcp-testrail`: JS/TS, README says MIT but no license file was verified; includes tools/resources/prompts and TestRail URL parsing.

## Public Skills And Extensions

- `bun913/mcp-testrail` includes `.claude/skills` for E2E setup/testing. These are live-TestRail oriented and are not reused.
- `alirezarezvani/claude-skills` includes TestRail/Playwright skill material and advertises Claude, Codex, Gemini CLI, and Antigravity compatibility.
- explainx.ai lists a `testrail` skill for Playwright/TestRail synchronization.
- MCP.Directory lists broader Playwright tooling with TestRail MCP integration.
- No standalone TestRail `gemini-extension.json` or Codex-only TestRail skill was found in the searched results.

## Local Source Findings

- `testrail-api/` Python bindings are permissively licensed and show the proven URL pattern `base_url + index.php?/api/v2/`, Basic Auth, JSON POSTs, and multipart attachment uploads. They lack endpoint-specific wrappers, timeout configuration, redaction, safety gates, package metadata, and tests. This project uses a new direct HTTP client and reuses only those concepts.
- `trcli/` provides proven parser/upload behavior but is CLI-oriented: mutable environment, prompts, `exit(1)`, startup/version behavior, logging, and live write paths. The MCP bridge does not import and run TRCLI internals. It validates/previews locally and can run fixed TRCLI argv only after upload gates pass.
- `automation-frameworks-integration/` shows report producer and upload patterns. The bridge preserves parser-specific flags conceptually but does not run sample frameworks or regenerate fixtures.
- `testrail-custom/` contains useful endpoint examples and safety anti-patterns such as disabled TLS and browser-visible credentials. No code is reused.

## Reuse Decision

No public code was copied. Conceptual reuse only:

- TestRail API endpoint taxonomy.
- MCP tool grouping and resource/prompt ideas.
- Basic Auth and `index.php?/api/v2/` path construction.
- Read/write/upload classification.
- Conservative TRCLI preview-first workflows.

This server differs by enforcing root-only `.env`, TLS verification default true, secret redaction, read-only defaults, strict mutation/upload gates, project allowlists, attachment root restrictions, no raw API escape hatch, and mocked tests only.
