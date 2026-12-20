from __future__ import annotations

from pathlib import Path

import pytest

from nojutsu_mcp.server import registered_tool_names
from nojutsu_mcp.tools import TOOL_NAMES, ToolError, delete_bill, healthcheck, list_bills, post_bill


def test_registered_tool_names() -> None:
    assert registered_tool_names() == TOOL_NAMES
    assert TOOL_NAMES == (
        "list_bills",
        "post_bill",
        "delete_bill",
        "list_goals",
        "post_goal",
        "delete_goal",
        "list_projects",
        "post_project",
        "delete_project",
        "list_tools",
        "post_tool",
        "delete_tool",
        "healthcheck",
    )


def test_post_bill_round_trip(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("NOJUTSU_MCP_BILLS_FILE", str(tmp_path / "bills.json"))
    post_bill(
        id="starlink",
        name="Starlink",
        place="house",
        cadence="monthly",
        dueDay=25,
        match=["starlink"],
    )
    items = list_bills()["items"]
    assert items[0]["id"] == "starlink"
    assert "amount" not in items[0]


def test_post_bill_amount_is_tool_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("NOJUTSU_MCP_BILLS_FILE", str(tmp_path / "bills.json"))
    with pytest.raises(ToolError, match="identity only"):
        post_bill(id="x", name="X", place="house", cadence="monthly", dueDay=1, amount="12.00")


def test_healthcheck_reports_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("NOJUTSU_MCP_BILLS_FILE", str(tmp_path / "bills.json"))
    status = healthcheck()
    assert status["ok"] is True
    assert status["count"] == 0
    assert str(tmp_path / "bills.json") in status["path"]


def test_delete_missing_is_tool_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("NOJUTSU_MCP_BILLS_FILE", str(tmp_path / "bills.json"))
    with pytest.raises(ToolError, match="not found"):
        delete_bill("missing")
