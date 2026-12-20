from __future__ import annotations

import json
from pathlib import Path

import pytest

from nojutsu_mcp.store import (
    AMOUNT_KEYS,
    StoreError,
    bills_path,
    delete_bill,
    list_bills,
    post_bill,
)


def test_list_bills_empty(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("NOJUTSU_MCP_BILLS_FILE", str(tmp_path / "bills.json"))
    assert list_bills() == {"items": []}


def test_post_bill_writes_identity(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "bills.json"
    monkeypatch.setenv("NOJUTSU_MCP_BILLS_FILE", str(path))
    posted = post_bill(
        {
            "id": "propane",
            "name": "Ranch propane",
            "blurb": "Tank fill.",
            "place": "ranch",
            "cadence": "monthly",
            "dueDay": 12,
            "payFrom": "Ally",
            "match": ["propane", "amerigas"],
            "owners": ["household"],
        }
    )
    assert posted["id"] == "propane"
    assert "amount" not in posted
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["items"][0]["id"] == "propane"
    assert bills_path() == path.resolve()


def test_post_bill_rejects_amount(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("NOJUTSU_MCP_BILLS_FILE", str(tmp_path / "bills.json"))
    for key in AMOUNT_KEYS:
        with pytest.raises(StoreError, match="identity only"):
            post_bill(
                {
                    "id": "x",
                    "name": "X",
                    "place": "house",
                    "cadence": "monthly",
                    "dueDay": 1,
                    key: 1,
                }
            )


def test_post_bill_keeps_welcome(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "bills.json"
    monkeypatch.setenv("NOJUTSU_MCP_BILLS_FILE", str(path))
    path.write_text(
        '{"welcome": "House and ranch bills — identities only.", "items": []}\n',
        encoding="utf-8",
    )
    post_bill({"id": "well", "name": "Well", "place": "ranch", "cadence": "yearly", "dueDay": 1})
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["welcome"] == "House and ranch bills — identities only."
    assert data["items"][0]["id"] == "well"


def test_delete_bill(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("NOJUTSU_MCP_BILLS_FILE", str(tmp_path / "bills.json"))
    post_bill({"id": "well", "name": "Well", "place": "ranch", "cadence": "yearly", "dueDay": 1})
    assert delete_bill("well")["deleted"] == "well"
    assert list_bills()["items"] == []
