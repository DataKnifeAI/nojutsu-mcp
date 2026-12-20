from __future__ import annotations

from pathlib import Path

import pytest

from nojutsu_mcp.tools import (
    ToolError,
    delete_goal,
    delete_project,
    delete_tool,
    list_goals,
    list_projects,
    list_tools,
    post_goal,
    post_project,
    post_tool,
)


def _board_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("NOJUTSU_MCP_GOALS_FILE", str(tmp_path / "goals.json"))
    monkeypatch.setenv("NOJUTSU_MCP_PROJECTS_FILE", str(tmp_path / "projects.json"))
    monkeypatch.setenv("NOJUTSU_MCP_TOOLS_FILE", str(tmp_path / "tools.json"))
    monkeypatch.setenv("NOJUTSU_MCP_BILLS_FILE", str(tmp_path / "bills.json"))


def test_post_goal_round_trip(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _board_env(tmp_path, monkeypatch)
    posted = post_goal(
        id="stand-up-overlay",
        name="Stand up overlay",
        blurb="Deckprism amounts on the board.",
        due="2026-12-31",
        owners=["household"],
        tasks=[{"id": "task-1", "text": "Merge Deckprism #4", "done": False}],
    )
    assert posted["id"] == "stand-up-overlay"
    assert posted["due"] == "2026-12-31"
    assert posted["tasks"][0]["text"] == "Merge Deckprism #4"
    assert "amount" not in posted
    items = list_goals()["items"]
    assert items[0]["id"] == "stand-up-overlay"


def test_post_goal_rejects_amount(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _board_env(tmp_path, monkeypatch)
    with pytest.raises(ToolError, match="identity only"):
        post_goal(id="x", name="X", due="2026-12-31", amount="12.00")


def test_delete_goal(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _board_env(tmp_path, monkeypatch)
    post_goal(id="gone", name="Gone", due="2026-12-31")
    assert delete_goal("gone")["deleted"] == "gone"
    assert list_goals()["items"] == []


def test_post_project_round_trip(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _board_env(tmp_path, monkeypatch)
    posted = post_project(
        id="garage-shelf",
        name="Garage shelf",
        due="2027-01-15",
        tags=["garage"],
    )
    assert posted["id"] == "garage-shelf"
    assert list_projects()["items"][0]["name"] == "Garage shelf"


def test_post_tool_round_trip(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _board_env(tmp_path, monkeypatch)
    posted = post_tool(
        id="dockfire",
        name="DockFire",
        url="https://dockfire.dataknife.net/",
        linkLabel="Open services",
        status="live",
    )
    assert posted["url"].startswith("https://")
    assert list_tools()["items"][0]["id"] == "dockfire"


def test_delete_missing_project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _board_env(tmp_path, monkeypatch)
    with pytest.raises(ToolError, match="not found"):
        delete_project("missing")


def test_delete_tool(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _board_env(tmp_path, monkeypatch)
    post_tool(id="tmp", name="Tmp")
    assert delete_tool("tmp")["deleted"] == "tmp"
    assert list_tools()["items"] == []


def test_post_goal_omits_due(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _board_env(tmp_path, monkeypatch)
    posted = post_goal(id="later", name="Later")
    assert "due" not in posted
    assert list_goals()["items"][0]["id"] == "later"


def test_post_goal_rejects_impossible_date(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _board_env(tmp_path, monkeypatch)
    with pytest.raises(ToolError, match="due must be YYYY-MM-DD"):
        post_goal(id="x", name="X", due="2026-02-31")


def test_post_tool_rejects_http(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _board_env(tmp_path, monkeypatch)
    with pytest.raises(ToolError, match="https"):
        post_tool(id="x", name="X", url="http://example.invalid/")
