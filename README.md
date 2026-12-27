# nojutsu-mcp

Hermes MCP for the [Nojutsu](https://github.com/DataKnifeAI/nojutsu) household board. Post **bill identities**, goals, projects, and catalog tools. Amounts stay on Deckprism overlay — they are not accepted here.

Skip-graphic: no README hero yet.

## Tools

| Tool | Does |
|------|------|
| `list_bills` / `post_bill` / `delete_bill` | Bill identities (`place`, `cadence`, `dueDay`, `match`) |
| `list_goals` / `post_goal` / `delete_goal` | Goals (optional `due` YYYY-MM-DD, optional `tasks`) |
| `list_projects` / `post_project` / `delete_project` | Projects (same shape as goals) |
| `list_tools` / `post_tool` / `delete_tool` | Catalog tools (optional `https` url) |
| `healthcheck` | Paths and counts |

Stores: `NOJUTSU_MCP_BILLS_FILE` / `GOALS` / `PROJECTS` / `TOOLS`, else `~/.config/nojutsu-mcp/{kind}.json`. Same item shapes as Nojutsu `site/bills.json` and `site/catalog.json`.

## Cluster

Streamable HTTP in namespace `mcp-servers` (Harbor `library/nojutsu-mcp`). Manifests: `deploy/k8s/prod/nojutsu-mcp.yaml`. ClusterIP only — no public HTTPRoute. Hermes on the same cluster talks to `http://nojutsu-mcp.mcp-servers.svc.cluster.local:8000/mcp`.

## Hermes (stdio, laptop only)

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
