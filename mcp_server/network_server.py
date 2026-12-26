
import json

from mcp.server.fastmcp import FastMCP

from mcp_server.database_tools import (
    get_allowed_database_schema,
    execute_readonly_query
)


mcp = FastMCP("Network Server")


@mcp.resource("network://database/schema")
def database_schema_resource() -> str:
    """Provides database schema and data dictionary for internal agent context."""

    schema = get_allowed_database_schema()

    return json.dumps(
        schema,
        ensure_ascii=False,
        indent=2
    )


@mcp.tool()
def run_database_query(
    query: str,
    offset: int = 0,
    page_size: int = 100
):
    """
    Execute a read-only SQL query against the network database.

    Results are returned in pages.
    Use next_offset from the previous result to retrieve the next page.
    Do not add LIMIT or OFFSET to the SQL query.
    """

    return execute_readonly_query(
        query=query,
        offset=offset,
        page_size=page_size
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
