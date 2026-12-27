"""Serve stdio or Streamable HTTP MCP for Hermes."""

from __future__ import annotations

import argparse
import os
import sys

from nojutsu_mcp.tools import ToolError, healthcheck


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="nojutsu-mcp",
        description="Nojutsu board MCP: post bill identities (no amounts).",
    )
    sub = parser.add_subparsers(dest="cmd")
    serve = sub.add_parser("serve", help="MCP server (stdio default)")
    serve.set_defaults(cmd="serve")
    serve.add_argument(
        "--http",
        action="store_true",
        help="Streamable HTTP on --host/--port (cluster). Default is stdio.",
    )
    serve.add_argument("--host", default=os.environ.get("MCP_HOST", "127.0.0.1"))
    serve.add_argument("--port", default=os.environ.get("MCP_PORT", "8000"))
    health = sub.add_parser("health", help="print store path and count")
    health.set_defaults(cmd="health")
    args = parser.parse_args(argv)
    cmd = args.cmd or "serve"
    if cmd == "serve":
        from nojutsu_mcp.server import run

        if getattr(args, "http", False) or os.environ.get("MCP_TRANSPORT") == "http":
            try:
                port = int(args.port)
            except (TypeError, ValueError):
                print("nojutsu-mcp: invalid --port / MCP_PORT", file=sys.stderr)
                return 2
            run(transport="http", host=args.host, port=port)
        else:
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
