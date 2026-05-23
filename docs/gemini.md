# Gemini CLI Setup

Verified locally with Gemini CLI `0.42.0`.

## Install Extension

From `testrail-mcp-server`:

```bash
gemini extensions install ./gemini-extension
```

For local development where changes should be reflected immediately:

```bash
gemini extensions link ./gemini-extension
```

## Verify

```bash
gemini extensions list
gemini mcp list
```

Inside Gemini CLI, use:

```text
/mcp
```

Some Gemini versions also support `/mcp desc` and `/mcp schema`.

## CWD Note

`gemini-extension/gemini-extension.json` uses:

```json
"cwd": "../"
```

This is intended for local installation from the `testrail-mcp-server/gemini-extension` directory. If your Gemini CLI copies extensions to a cache and relative `cwd` no longer points to the server root, configure the MCP server manually with an absolute `cwd` pointing to `testrail-mcp-server`.

Manual MCP example:

```bash
gemini mcp add testrail pyenv exec python -m testrail_mcp_server
```

Then ensure the Gemini settings entry uses the server root as `cwd`.

## Safety

`GEMINI.md` mirrors the Codex skill:

- read-only tools first;
- no secrets in chat;
- exact IDs for writes;
- preview uploads first;
- no live writes/uploads unless all gates pass.

## Update Or Reload

Use:

```bash
gemini extensions update testrail-mcp-server
```

For linked extensions, restart Gemini CLI or reload the session after changing manifest or context files.
