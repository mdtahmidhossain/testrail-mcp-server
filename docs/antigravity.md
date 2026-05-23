# Antigravity Notes

Gemini CLI consumer/free access is transitioning toward Antigravity CLI. Keep this project reusable by treating the MCP server as the stable integration point and the Gemini extension as a packaging layer.

## Migration Shape

Expected reusable pieces:

- Python MCP server command: `pyenv exec python -m testrail_mcp_server`
- Server root cwd: absolute path to `testrail-mcp-server`
- Root-only `.env`
- Safety instructions from `gemini-extension/GEMINI.md`
- Codex skill references under `.agents/skills/testrail-mcp-server`

## Antigravity MCP Config

Current public migration notes observed in installed Gemini extension material describe Antigravity MCP config under:

```text
~/.gemini/antigravity/mcp_config.json
```

For local stdio servers, use the equivalent of:

```json
{
  "mcpServers": {
    "testrail": {
      "command": "pyenv",
      "args": ["exec", "python", "-m", "testrail_mcp_server"],
      "cwd": "/ABSOLUTE/PATH/TO/testrail-mcp-server"
    }
  }
}
```

Restart Antigravity after changes.

## Caveat

Antigravity extension/plugin packaging is not finalized here. The documented migration path is MCP-first so the same server can be reused when Antigravity plugin packaging stabilizes.
