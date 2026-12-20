"""MCP tool bodies. Identities only — no amounts."""

from __future__ import annotations

from typing import Any

from nojutsu_mcp.store import StoreError, bills_path
from nojutsu_mcp.store import delete_bill as store_delete
from nojutsu_mcp.store import list_bills as store_list
from nojutsu_mcp.store import post_bill as store_post

TOOL_NAMES = ("list_bills", "post_bill", "delete_bill", "healthcheck")


class ToolError(RuntimeError):
    """Raised to fail the MCP tool call (isError)."""


def list_bills() -> dict[str, Any]:
    try:
        return store_list()
    except StoreError as exc:
        raise ToolError(str(exc)) from exc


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
    try:
        return store_post(payload)
    except StoreError as exc:
        raise ToolError(str(exc)) from exc


def delete_bill(id: str) -> dict[str, str]:
    try:
        return store_delete(id)
    except StoreError as exc:
        raise ToolError(str(exc)) from exc


def healthcheck() -> dict[str, Any]:
    path = bills_path()
    try:
        items = store_list()["items"]
    except StoreError as exc:
        raise ToolError(str(exc)) from exc
    return {
        "ok": True,
        "count": len(items),
        "path": str(path),
        "exists": path.is_file(),
    }
