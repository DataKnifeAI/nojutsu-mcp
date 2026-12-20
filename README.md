# nojutsu-mcp

Hermes MCP for the [Nojutsu](https://github.com/DataKnifeAI/nojutsu) household board. Post **bill identities** (name, house/ranch, cadence, due day, memo match). Amounts stay on Deckprism overlay — they are not accepted here.

Skip-graphic: no README hero yet.

## Tools

| Tool | Does |
|------|------|
| `list_bills` | Identities in the store (no amounts) |
| `post_bill` | Upsert identity (`id`, `name`, `place`, `cadence`, `dueDay`, `match`) |
| `delete_bill` | Remove by `id` |
| `healthcheck` | Path and count |

Store file: `NOJUTSU_MCP_BILLS_FILE` or `~/.config/nojutsu-mcp/bills.json`. Same item shape as Nojutsu `site/bills.json`. This slice is laptop stdio; live board merge is a later pair with overlay.

## Hermes

```bash
uv sync
printf 'Y\n' | hermes mcp add nojutsu -- uv --directory /mnt/game2/git/nojutsu-mcp run nojutsu-mcp serve
hermes config set mcp_servers.nojutsu.sampling.enabled false
hermes mcp get nojutsu --probe
```

## Dev

```bash
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'
make verify
```
