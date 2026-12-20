# Agent instructions

nojutsu-mcp: Hermes MCP for the Nojutsu household board. Post bill
identities, goals, projects, and catalog tools (no amounts). Deckprism
remains the bank window.

Follow org defaults: https://github.com/DataKnifeAI/.github/blob/main/AGENTS.md
Shared skills: https://github.com/DataKnifeAI/agent-skills

Do not add vendor-only instruction files (`CLAUDE.md`, `.cursorrules`, Copilot
copies, Cursor `.mdc`).

- Do not store amounts, lastPaid, pending, Access URLs, or overlay JSON.
- Do not add pay, transfer, or claim tools.
- sampling.enabled must stay false on the Hermes server entry.
- GitLab mirror (later): `dk-raas/dkai/tools/nojutsu-mcp`.
