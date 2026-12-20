"""Bill identity store. Amounts never land here."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

AMOUNT_KEYS = ("amount", "lastPaid", "pending", "last_paid", "dollars")
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}$")
PLACES = frozenset({"house", "ranch"})
CADENCES = frozenset({"monthly", "yearly", "weekly"})
IDENTITY_KEYS = (
    "id",
    "name",
    "blurb",
    "place",
    "cadence",
    "dueDay",
    "payFrom",
    "match",
    "owners",
)


class StoreError(ValueError):
    """Identity validation or missing bill."""


def bills_path() -> Path:
    raw = os.environ.get("NOJUTSU_MCP_BILLS_FILE")
    if raw:
        return Path(raw).expanduser().resolve()
    return Path.home().joinpath(".config", "nojutsu-mcp", "bills.json").resolve()


def list_bills() -> dict[str, Any]:
    return {"items": [_identity_only(item) for item in _load()["items"]]}


def post_bill(payload: dict[str, Any]) -> dict[str, Any]:
    item = _normalize(payload)
    data = _load()
    items = data["items"]
    for i, existing in enumerate(items):
        if existing.get("id") == item["id"]:
            items[i] = item
            break
    else:
        items.append(item)
    _save(data)
    return dict(item)


def delete_bill(bill_id: str) -> dict[str, str]:
    data = _load()
    before = len(data["items"])
    data["items"] = [item for item in data["items"] if item.get("id") != bill_id]
    if len(data["items"]) == before:
        raise StoreError(f"bill not found: {bill_id}")
    _save(data)
    return {"deleted": bill_id}


def _load() -> dict[str, Any]:
    path = bills_path()
    if not path.is_file():
        return {"welcome": "House and ranch bills — identities only.", "items": []}
    try:
        parsed = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise StoreError("bills file unreadable") from exc
    items = parsed.get("items") if isinstance(parsed, dict) else None
    if not isinstance(items, list):
        raise StoreError("bills file unreadable")
    return {
        "welcome": parsed.get("welcome", "House and ranch bills — identities only."),
        "items": items,
    }


def _save(data: dict[str, Any]) -> None:
    path = bills_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def _identity_only(item: Any) -> dict[str, Any]:
    if not isinstance(item, dict):
        raise StoreError("bills file unreadable")
    return {k: item[k] for k in IDENTITY_KEYS if k in item}


def _normalize(payload: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise StoreError("identity only")
    for key in AMOUNT_KEYS:
        if key in payload and payload[key] is not None:
            raise StoreError("identity only")
    bill_id = str(payload.get("id") or "").strip()
    if not ID_RE.match(bill_id):
        raise StoreError("id must be a lowercase slug")
    name = str(payload.get("name") or "").strip()
    if not name:
        raise StoreError("name is required")
    place = str(payload.get("place") or "").strip()
    if place not in PLACES:
        raise StoreError("place must be house or ranch")
    cadence = str(payload.get("cadence") or "").strip()
    if cadence not in CADENCES:
        raise StoreError("cadence must be monthly, yearly, or weekly")
    due_day = payload.get("dueDay")
    if not isinstance(due_day, int) or isinstance(due_day, bool) or not 1 <= due_day <= 28:
        raise StoreError("dueDay must be 1-28")
    match = payload.get("match", [])
    if match is None:
        match = []
    if not isinstance(match, list) or not all(isinstance(m, str) and m.strip() for m in match):
        raise StoreError("match must be a list of strings")
    owners = payload.get("owners", ["household"])
    if owners is None:
        owners = ["household"]
    if not isinstance(owners, list) or not all(isinstance(o, str) and o.strip() for o in owners):
        raise StoreError("owners must be a list of strings")
    item: dict[str, Any] = {
        "id": bill_id,
        "name": name,
        "place": place,
        "cadence": cadence,
        "dueDay": due_day,
        "match": [m.strip() for m in match],
        "owners": [o.strip() for o in owners],
    }
    blurb = str(payload.get("blurb") or "").strip()
    if blurb:
        item["blurb"] = blurb
    pay_from = str(payload.get("payFrom") or "").strip()
    if pay_from:
        item["payFrom"] = pay_from
    return item
