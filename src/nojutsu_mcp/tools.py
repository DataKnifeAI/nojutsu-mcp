"""MCP tool bodies. Identities only — no amounts."""

from __future__ import annotations

from typing import Any

from nojutsu_mcp.store import KINDS, StoreError, bills_path, kind_path
from nojutsu_mcp.store import delete_item as store_delete
from nojutsu_mcp.store import list_items as store_list
from nojutsu_mcp.store import post_item as store_post

TOOL_NAMES = (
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


class ToolError(RuntimeError):
    """Raised to fail the MCP tool call (isError)."""


def _wrap(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except StoreError as exc:
        raise ToolError(str(exc)) from exc


def list_bills() -> dict[str, Any]:
    return _wrap(store_list, "bills")


def list_goals() -> dict[str, Any]:
    return _wrap(store_list, "goals")


def list_projects() -> dict[str, Any]:
    return _wrap(store_list, "projects")


def list_tools() -> dict[str, Any]:
    return _wrap(store_list, "tools")


def post_bill(
    id: str,
    name: str,
    place: str,
    cadence: str,
    dueDay: int,
    blurb: str = "",
    payFrom: str = "",
    match: list[str] | None = None,
    owners: list[str] | None = None,
    **forbidden: Any,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "id": id,
        "name": name,
        "place": place,
        "cadence": cadence,
        "dueDay": dueDay,
        "blurb": blurb,
        "payFrom": payFrom,
        "match": match or [],
        "owners": owners or ["household"],
    }
    payload.update(forbidden)
    return _wrap(store_post, "bills", payload)


def post_goal(
    id: str,
    name: str,
    blurb: str = "",
    due: str = "",
    status: str = "active",
    owners: list[str] | None = None,
    tags: list[str] | None = None,
    tasks: list[dict[str, Any]] | None = None,
    **forbidden: Any,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "id": id,
        "name": name,
        "blurb": blurb,
        "due": due,
        "status": status,
        "owners": owners or ["household"],
        "tags": tags or [],
        "tasks": tasks or [],
    }
    payload.update(forbidden)
    return _wrap(store_post, "goals", payload)


def post_project(
    id: str,
    name: str,
    blurb: str = "",
    due: str = "",
    status: str = "active",
    owners: list[str] | None = None,
    tags: list[str] | None = None,
    tasks: list[dict[str, Any]] | None = None,
    **forbidden: Any,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "id": id,
        "name": name,
        "blurb": blurb,
        "due": due,
        "status": status,
        "owners": owners or ["household"],
        "tags": tags or [],
        "tasks": tasks or [],
    }
    payload.update(forbidden)
    return _wrap(store_post, "projects", payload)


def post_tool(
    id: str,
    name: str,
    blurb: str = "",
    status: str = "live",
    owners: list[str] | None = None,
    tags: list[str] | None = None,
    url: str = "",
    linkLabel: str = "",
    **forbidden: Any,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "id": id,
        "name": name,
        "blurb": blurb,
        "status": status,
        "owners": owners or ["household"],
        "tags": tags or [],
        "url": url,
        "linkLabel": linkLabel,
    }
    payload.update(forbidden)
    return _wrap(store_post, "tools", payload)


def delete_bill(id: str) -> dict[str, str]:
    return _wrap(store_delete, "bills", id)


def delete_goal(id: str) -> dict[str, str]:
    return _wrap(store_delete, "goals", id)


def delete_project(id: str) -> dict[str, str]:
    return _wrap(store_delete, "projects", id)


def delete_tool(id: str) -> dict[str, str]:
    return _wrap(store_delete, "tools", id)


def healthcheck() -> dict[str, Any]:
    path = bills_path()
    try:
        counts = {kind: len(store_list(kind)["items"]) for kind in KINDS}
    except StoreError as exc:
        raise ToolError(str(exc)) from exc
    return {
        "ok": True,
        "count": counts["bills"],
        "counts": counts,
        "path": str(path),
        "exists": path.is_file(),
        "paths": {kind: str(kind_path(kind)) for kind in KINDS},
    }
