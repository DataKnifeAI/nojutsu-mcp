"""Serve stdio MCP for Hermes."""

from __future__ import annotations

import argparse
import sys

from nojutsu_mcp.tools import ToolError, healthcheck


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="nojutsu-mcp",
        description="Nojutsu board MCP: post bill identities (no amounts).",
    )
    sub = parser.add_subparsers(dest="cmd")
    serve = sub.add_parser("serve", help="stdio MCP (default)")
    serve.set_defaults(cmd="serve")
    health = sub.add_parser("health", help="print store path and count")
    health.set_defaults(cmd="health")
    args = parser.parse_args(argv)
    cmd = args.cmd or "serve"
    if cmd == "serve":
        from nojutsu_mcp.server import run

        run()
        return 0
    if cmd == "health":
        try:
            status = healthcheck()
        except ToolError as exc:
            print(exc, file=sys.stderr)
            return 1
        for key, value in status.items():
            print(f"{key}: {value}")
        return 0
    parser.error("unknown command")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
