"""MCP server. Tools: bills, goals, projects, tools (no amounts)."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from nojutsu_mcp.tools import (
    TOOL_NAMES,
    delete_bill,
    delete_goal,
    delete_project,
    delete_tool,
    healthcheck,
    list_bills,
    list_goals,
    list_projects,
    list_tools,
    post_bill,
    post_goal,
    post_project,
    post_tool,
)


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

    @mcp.tool(name="list_goals", description="Goals on the household board. No amounts.")
    def tool_list_goals() -> dict:
        return list_goals()

    @mcp.tool(
        name="post_goal",
        description=(
            "Upsert a goal (id, name, optional due YYYY-MM-DD, optional tasks). No amounts."
        ),
    )
    def tool_post_goal(
        id: str,
        name: str,
        blurb: str = "",
        due: str = "",
        status: str = "active",
        owners: list[str] | None = None,
        tags: list[str] | None = None,
        tasks: list[dict] | None = None,
    ) -> dict:
        return post_goal(
            id=id,
            name=name,
            blurb=blurb,
            due=due,
            status=status,
            owners=owners,
            tags=tags,
            tasks=tasks,
        )

    @mcp.tool(name="delete_goal", description="Remove a goal by id.")
    def tool_delete_goal(id: str) -> dict:
        return delete_goal(id)

    @mcp.tool(name="list_projects", description="Projects on the household board. No amounts.")
    def tool_list_projects() -> dict:
        return list_projects()

    @mcp.tool(
        name="post_project",
        description=(
            "Upsert a project (id, name, optional due YYYY-MM-DD, optional tasks). No amounts."
        ),
    )
    def tool_post_project(
        id: str,
        name: str,
        blurb: str = "",
        due: str = "",
        status: str = "active",
        owners: list[str] | None = None,
        tags: list[str] | None = None,
        tasks: list[dict] | None = None,
    ) -> dict:
        return post_project(
            id=id,
            name=name,
            blurb=blurb,
            due=due,
            status=status,
            owners=owners,
            tags=tags,
            tasks=tasks,
        )

    @mcp.tool(name="delete_project", description="Remove a project by id.")
    def tool_delete_project(id: str) -> dict:
        return delete_project(id)

    @mcp.tool(name="list_tools", description="Catalog tools on the household board. No amounts.")
    def tool_list_tools() -> dict:
        return list_tools()

    @mcp.tool(
        name="post_tool",
        description="Upsert a catalog tool (id, name, optional https url). No amounts.",
    )
    def tool_post_tool(
        id: str,
        name: str,
        blurb: str = "",
        status: str = "live",
        owners: list[str] | None = None,
        tags: list[str] | None = None,
        url: str = "",
        linkLabel: str = "",
    ) -> dict:
        return post_tool(
            id=id,
            name=name,
            blurb=blurb,
            status=status,
            owners=owners,
            tags=tags,
            url=url,
            linkLabel=linkLabel,
        )

    @mcp.tool(name="delete_tool", description="Remove a catalog tool by id.")
    def tool_delete_tool(id: str) -> dict:
        return delete_tool(id)

    @mcp.tool(name="healthcheck", description="Store paths and item counts. No amounts.")
    def tool_healthcheck() -> dict:
        return healthcheck()


mcp = build_mcp()


def registered_tool_names() -> tuple[str, ...]:
    return TOOL_NAMES


def run(*, transport: str = "stdio", host: str = "127.0.0.1", port: int = 8000) -> None:
    if transport == "http":
        transport = "streamable-http"
    allowed = {"stdio", "streamable-http"}
    if transport not in allowed:
        raise ValueError(f"unknown transport: {transport}")
    if transport == "stdio":
        mcp.run(transport="stdio")
        return
    build_mcp(host=host, port=port).run(transport=transport)
