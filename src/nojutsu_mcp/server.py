"""MCP server. Tools: list/post/delete bill identities and health."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from nojutsu_mcp.tools import TOOL_NAMES, delete_bill, healthcheck, list_bills, post_bill


def build_mcp(**kwargs) -> FastMCP:
    mcp = FastMCP("nojutsu", **kwargs)
    register_tools(mcp)
    return mcp


def register_tools(mcp: FastMCP) -> None:
    @mcp.tool(name="list_bills", description="Bill identities on the household board. No amounts.")
    def tool_list_bills() -> dict:
        return list_bills()

    @mcp.tool(
        name="post_bill",
        description=(
            "Upsert a bill identity (id, name, place, cadence, dueDay, match). "
            "No amounts. place is house or ranch. dueDay is 1-28."
        ),
    )
    def tool_post_bill(
        id: str,
        name: str,
        place: str,
        cadence: str,
        dueDay: int,
        blurb: str = "",
        payFrom: str = "",
        match: list[str] | None = None,
        owners: list[str] | None = None,
    ) -> dict:
        return post_bill(
            id=id,
            name=name,
            place=place,
            cadence=cadence,
            dueDay=dueDay,
            blurb=blurb,
            payFrom=payFrom,
            match=match,
            owners=owners,
        )

    @mcp.tool(name="delete_bill", description="Remove a bill identity by id.")
    def tool_delete_bill(id: str) -> dict:
        return delete_bill(id)

    @mcp.tool(name="healthcheck", description="Store path and identity count. No amounts.")
    def tool_healthcheck() -> dict:
        return healthcheck()


mcp = build_mcp()


def registered_tool_names() -> tuple[str, ...]:
    return TOOL_NAMES


def run() -> None:
    mcp.run(transport="stdio")
