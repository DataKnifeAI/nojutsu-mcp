from __future__ import annotations

import pytest

from nojutsu_mcp.cli import main
from nojutsu_mcp.server import run


def test_serve_http_flag_calls_run(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: dict = {}

    def fake_run(**kwargs) -> None:
        seen.update(kwargs)

    monkeypatch.setattr("nojutsu_mcp.server.run", fake_run)
    assert main(["serve", "--http", "--host", "0.0.0.0", "--port", "8000"]) == 0
    assert seen["transport"] == "http"
    assert seen["host"] == "0.0.0.0"
    assert seen["port"] == 8000


def test_run_rejects_unknown_transport() -> None:
    with pytest.raises(ValueError, match="unknown transport"):
        run(transport="udp")
