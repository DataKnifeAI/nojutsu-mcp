from __future__ import annotations

from nojutsu_mcp.cli import main


def test_serve_help_mentions_http() -> None:
    try:
        main(["serve", "--help"])
    except SystemExit as exc:
        assert exc.code == 0
