# Open Questions

- Live TestRail validation is intentionally not possible unless a safe target and explicit approval are provided.
- Some TestRail endpoints vary by TestRail version or edition. Unsupported or uncertain endpoints should return explicit not-supported responses and be documented in `docs/api-coverage.md`.
- Gemini extension `cwd: "../"` was validated syntactically by Gemini CLI 0.42.0, but install-mode behavior may vary if Gemini copies extensions to a cache. `docs/gemini.md` documents the absolute `cwd` fallback.
- Antigravity plugin packaging was not implemented. `docs/antigravity.md` documents MCP-first reuse with an absolute `cwd`.
