"""Board store. Amounts never land here."""

from __future__ import annotations

import json
import os
import re
from datetime import date
from pathlib import Path
from typing import Any

AMOUNT_KEYS = ("amount", "lastPaid", "pending", "last_paid", "dollars")
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PLACES = frozenset({"house", "ranch"})
CADENCES = frozenset({"monthly", "yearly", "weekly"})
STATUSES = frozenset({"active", "live", "paused", "done", "planned"})
KINDS = ("bills", "goals", "projects", "tools")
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
CARD_KEYS = ("id", "name", "blurb", "due", "status", "owners", "tags", "tasks")
TOOL_KEYS = ("id", "name", "blurb", "status", "owners", "tags", "url", "linkLabel")
KIND_KEYS = {
    "bills": IDENTITY_KEYS,
    "goals": CARD_KEYS,
    "projects": CARD_KEYS,
    "tools": TOOL_KEYS,
}


class StoreError(ValueError):
    """Identity validation or missing item."""


def bills_path() -> Path:
    return kind_path("bills")


def kind_path(kind: str) -> Path:
    if kind not in KINDS:
        raise StoreError(f"unknown kind: {kind}")
    raw = os.environ.get(f"NOJUTSU_MCP_{kind.upper()}_FILE")
    if raw:
        return Path(raw).expanduser().resolve()
    return Path.home().joinpath(".config", "nojutsu-mcp", f"{kind}.json").resolve()


def list_bills() -> dict[str, Any]:
    return list_items("bills")


def post_bill(payload: dict[str, Any]) -> dict[str, Any]:
    return post_item("bills", payload)


def delete_bill(bill_id: str) -> dict[str, str]:
    return delete_item("bills", bill_id)


def list_items(kind: str) -> dict[str, Any]:
    if kind not in KIND_KEYS:
        raise StoreError(f"unknown kind: {kind}")
    keys = KIND_KEYS[kind]
    return {"items": [_pick(item, keys) for item in _load(kind)["items"]]}


def post_item(kind: str, payload: dict[str, Any]) -> dict[str, Any]:
    item = _normalize(kind, payload)
    data = _load(kind)
    items = data["items"]
    for i, existing in enumerate(items):
        if existing.get("id") == item["id"]:
            items[i] = item
            break
    else:
        items.append(item)
    _save(kind, data)
    return dict(item)


def delete_item(kind: str, item_id: str) -> dict[str, str]:
    data = _load(kind)
    before = len(data["items"])
    data["items"] = [item for item in data["items"] if item.get("id") != item_id]
    if len(data["items"]) == before:
        raise StoreError(f"{_singular(kind)} not found: {item_id}")
    _save(kind, data)
    return {"deleted": item_id}


def _singular(kind: str) -> str:
    return {"bills": "bill", "goals": "goal", "projects": "project", "tools": "tool"}[kind]


def _load(kind: str) -> dict[str, Any]:
    path = kind_path(kind)
    if not path.is_file():
        return {"items": []}
    try:
        parsed = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise StoreError(f"{kind} file unreadable") from exc
    items = parsed.get("items") if isinstance(parsed, dict) else None
    if not isinstance(items, list):
        raise StoreError(f"{kind} file unreadable")
    extra = {k: v for k, v in parsed.items() if k != "items"}
    extra["items"] = items
    return extra


def _save(kind: str, data: dict[str, Any]) -> None:
    path = kind_path(kind)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def _pick(item: Any, keys: tuple[str, ...]) -> dict[str, Any]:
    if not isinstance(item, dict):
        raise StoreError("file unreadable")
    return {k: item[k] for k in keys if k in item}


def _reject_amounts(obj: Any) -> None:
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key in AMOUNT_KEYS and value is not None:
                raise StoreError("identity only")
            _reject_amounts(value)
    elif isinstance(obj, list):
        for value in obj:
            _reject_amounts(value)


def _slug(payload: dict[str, Any]) -> str:
    item_id = str(payload.get("id") or "").strip()
    if not ID_RE.match(item_id):
        raise StoreError("id must be a lowercase slug")
    return item_id


def _name(payload: dict[str, Any]) -> str:
    name = str(payload.get("name") or "").strip()
    if not name:
        raise StoreError("name is required")
    return name


def _str_list(payload: dict[str, Any], key: str, default: list[str] | None = None) -> list[str]:
    value = payload.get(key, default if default is not None else [])
    if value is None:
        value = default if default is not None else []
    if not isinstance(value, list) or not all(
        isinstance(item, str) and item.strip() for item in value
    ):
        raise StoreError(f"{key} must be a list of strings")
    return [item.strip() for item in value]


def _status(payload: dict[str, Any], default: str) -> str:
    status = str(payload.get("status") or default).strip()
    if status not in STATUSES:
        raise StoreError("status must be active, live, paused, done, or planned")
    return status


def _due(payload: dict[str, Any]) -> str | None:
    due = str(payload.get("due") or "").strip()
    if not due:
        return None
    if not DATE_RE.match(due):
        raise StoreError("due must be YYYY-MM-DD")
    try:
        date.fromisoformat(due)
    except ValueError as exc:
        raise StoreError("due must be YYYY-MM-DD") from exc
    return due


def _tasks(payload: dict[str, Any]) -> list[dict[str, Any]]:
    raw = payload.get("tasks") or []
    if not isinstance(raw, list):
        raise StoreError("tasks must be a list")
    tasks: list[dict[str, Any]] = []
    for i, task in enumerate(raw, start=1):
        if not isinstance(task, dict):
            raise StoreError("tasks must be objects")
        text = str(task.get("text") or "").strip()
        if not text:
            raise StoreError("task text is required")
        task_id = str(task.get("id") or f"task-{i}").strip()
        if not ID_RE.match(task_id):
            raise StoreError("task id must be a lowercase slug")
        tasks.append({"id": task_id, "text": text, "done": bool(task.get("done"))})
    return tasks


def _normalize(kind: str, payload: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise StoreError("identity only")
    _reject_amounts(payload)
    if kind == "bills":
        return _normalize_bill(payload)
    if kind in {"goals", "projects"}:
        return _normalize_card(payload)
    if kind == "tools":
        return _normalize_tool(payload)
    raise StoreError(f"unknown kind: {kind}")


def _normalize_bill(payload: dict[str, Any]) -> dict[str, Any]:
    place = str(payload.get("place") or "").strip()
    if place not in PLACES:
        raise StoreError("place must be house or ranch")
    cadence = str(payload.get("cadence") or "").strip()
    if cadence not in CADENCES:
        raise StoreError("cadence must be monthly, yearly, or weekly")
    due_day = payload.get("dueDay")
    if not isinstance(due_day, int) or isinstance(due_day, bool) or not 1 <= due_day <= 28:
        raise StoreError("dueDay must be 1-28")
    item: dict[str, Any] = {
        "id": _slug(payload),
        "name": _name(payload),
        "place": place,
        "cadence": cadence,
        "dueDay": due_day,
        "match": _str_list(payload, "match", []),
        "owners": _str_list(payload, "owners", ["household"]),
    }
    blurb = str(payload.get("blurb") or "").strip()
    if blurb:
        item["blurb"] = blurb
    pay_from = str(payload.get("payFrom") or "").strip()
    if pay_from:
        item["payFrom"] = pay_from
    return item


def _normalize_card(payload: dict[str, Any]) -> dict[str, Any]:
    item: dict[str, Any] = {
        "id": _slug(payload),
        "name": _name(payload),
        "status": _status(payload, "active"),
        "owners": _str_list(payload, "owners", ["household"]),
        "tags": _str_list(payload, "tags", []),
        "tasks": _tasks(payload),
    }
    due = _due(payload)
    if due:
        item["due"] = due
    blurb = str(payload.get("blurb") or "").strip()
    if blurb:
        item["blurb"] = blurb
    return item


def _normalize_tool(payload: dict[str, Any]) -> dict[str, Any]:
    item: dict[str, Any] = {
        "id": _slug(payload),
        "name": _name(payload),
        "status": _status(payload, "live"),
        "owners": _str_list(payload, "owners", ["household"]),
        "tags": _str_list(payload, "tags", []),
    }
    blurb = str(payload.get("blurb") or "").strip()
    if blurb:
        item["blurb"] = blurb
    url = str(payload.get("url") or "").strip()
    if url:
        if not url.startswith("https://"):
            raise StoreError("url must be https")
        item["url"] = url
    label = str(payload.get("linkLabel") or "").strip()
    if label:
        item["linkLabel"] = label
    return item
