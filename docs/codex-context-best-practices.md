# Codex Context Best Practices

Research date: 2026-05-24.

## Sources Checked

- OpenAI Codex config basics: https://developers.openai.com/codex/config-basic
- OpenAI Codex advanced config: https://developers.openai.com/codex/config-advanced
- OpenAI Codex config reference: https://developers.openai.com/codex/config-reference
- OpenAI Codex MCP: https://developers.openai.com/codex/mcp
- OpenAI Codex skills: https://developers.openai.com/codex/skills
- OpenAI Codex subagents: https://developers.openai.com/codex/subagents
- OpenAI Codex CLI slash commands: https://developers.openai.com/codex/cli/slash-commands
- OpenAI Codex permissions: https://developers.openai.com/codex/permissions
- OpenAI API compaction guide: https://developers.openai.com/api/docs/guides/compaction
- Local CLI checks: `codex --version`, `codex --help`, `codex mcp --help`, `codex mcp add --help`, `codex plugin --help`, `codex features list`, `codex doctor`.

## Findings

- Codex supports project and user config. User config lives at `~/.codex/config.toml`; trusted project config can live at `.codex/config.toml`. CLI flags and `--config` overrides have highest precedence.
- MCP servers can be configured with `codex mcp add` or `[mcp_servers.<name>]` tables in config. STDIO servers use `command`, optional `args`, optional `env`, optional `env_vars`, optional `cwd`, and optional timeouts.
- `/mcp` verifies active MCP servers in the TUI. `/status` shows current model, approval policy, writable roots, and remaining context. `/model`, `/permissions`, `/approve`, `/raw`, and `/agent` are relevant operational commands.
- Skills are discovered from `.agents/skills` and other scopes. Codex first sees only name, description, and path, then loads `SKILL.md` on demand. Keep skill metadata concise and move detailed material into `references/`.
- Plugins bundle skills, app integrations, and MCP servers. Current docs recommend plugins as the installable distribution unit when reusable skills and integrations should be shared.
- Subagents are enabled by default in current Codex releases and are explicitly requested by the user. They are useful for parallel read-heavy codebase exploration and can be inspected with `/agent`.
- Subagents inherit sandbox and approval policy. Custom agents can override settings, including read-only sandbox mode.
- Permission profiles provide least-privilege filesystem/network boundaries. Built-ins are `:read-only`, `:workspace`, and `:danger-full-access`; use broad access only intentionally.
- Codex can compact long conversations automatically. The general compaction guidance is to preserve key state and discard noisy context; for this task, durable notes should live in docs files rather than only the chat.
- Local `codex doctor` showed Codex CLI 0.133.0, `multi_agent` stable/on, plugins stable/on, skills available, and one configured MCP server. The active CLI environment was sandboxed with OnRequest approval at the time of the check.

## Applied Practices For This Project

- Keep durable decisions in `docs/implementation-log.md`, source map notes in `docs/context-map.md`, unresolved items in `docs/open-questions.md`, and the work plan in `docs/implementation-plan.md`.
- Keep the main conversation focused on decisions and outcomes; avoid pasting long logs, raw API bodies, `.env` contents, or generated artifacts.
- Use subagents only for read-only sidecar research and require each subagent to confirm no file changes.
- Prefer MCP configuration over ad-hoc scripts for Codex/Gemini operator workflows.
- Provide a project skill under `.agents/skills/testrail-mcp-server` with concise trigger metadata and detailed references.
- Provide `.codex/config.toml.example` with conservative MCP timeouts and prompt approval mode for TestRail tools.
- Document `/mcp`, `/status`, `/model`, `/permissions`, `/approve`, `/raw`, and `/agent` in operator docs.
- Keep `.env` behavior explicit: load only `./testrail-mcp-server/.env`, never print secrets, and default TLS verification to true.
- Treat writes, uploads, attachments, shell execution, and live TestRail calls as safety-critical. Default to read-only and dry-run behavior.
