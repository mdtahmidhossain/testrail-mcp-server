# Implementation Plan

## Scope

Create `./testrail-mcp-server` as an independent Python project that exposes a TestRail API v2 MCP server over stdio, plus Codex and Gemini operator instructions.

## Plan

1. Complete discovery and record research.
   - Verify no local skills/MCP/Gemini extensions already exist.
   - Summarize public TestRail MCP projects and skills.
   - Record local repo findings from read-only subagents.

2. Build the Python project skeleton.
   - Use latest stable Python 3.14.x from pyenv.
   - Create `venv314X`, set `pyenv local`, and install dev dependencies.
   - Add package, docs, skill, Gemini extension, and Codex config files.

3. Implement core server behavior.
   - Root-only `.env` loader and config validation.
   - Redaction, JSON-safe serialization, pagination helpers, safety gates.
   - Direct HTTP TestRail API v2 client with Basic Auth, timeouts, TLS verify, and structured errors.

4. Implement MCP surface.
   - Register stdio FastMCP server.
   - Add read tools broadly and gate mutating/upload/destructive tools.
   - Add useful MCP resources and prompts.
   - Keep unsupported endpoints explicit rather than faked.

5. Implement TRCLI bridge safely.
   - Detect local `trcli`.
   - Validate/preview/build upload commands.
   - Gate actual upload behind mutation/upload flags, confirm, and dry-run false.

6. Add docs and operator guidance.
   - README, safety, tools, API coverage, Codex, Gemini, Antigravity notes.
   - Codex skill references.
   - Gemini extension validated against current CLI.

7. Add mocked tests and run targeted verification.
   - `python -m pytest`
   - `python -m ruff check .`
   - `python -m ruff format --check .`
   - `python -m mypy src` if configured.

## Safety Constraints

- No live TestRail API calls in tests or setup.
- No E2E, Jenkins, browser automation, CI-triggering, or credentialed commands.
- No `.env` printing or committed secrets.
- TLS verification defaults to true.
- Mutation and upload tools default to blocked/dry-run.
