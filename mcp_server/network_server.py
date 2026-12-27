import json

from mcp.server.fastmcp import FastMCP

from mcp_server.database_tools import (
    get_allowed_database_schema,
    execute_readonly_query,
    execute_verified_query
)

from mcp_server.query_templates import QueryTemplateManager


mcp = FastMCP("Network Server")

query_manager = QueryTemplateManager()


@mcp.resource("network://database/schema")
def database_schema_resource() -> str:
    """
    Provides the database schema and data dictionary
    as an MCP resource.
    """

    schema = get_allowed_database_schema()

    return json.dumps(
        schema,
        ensure_ascii=False,
        indent=2
    )


@mcp.tool()
def get_database_schema():
    """
    Retrieve the allowed database schema and data dictionary.

    Use this tool only when no verified query can answer
    the user's database-related request and SQL generation
    is required.
    """

    schema = get_allowed_database_schema()

    return schema


@mcp.tool()
def run_database_query(
    query: str,
    offset: int = 0,
    page_size: int = 100
):
    """
    Execute a read-only SQL query against the network database.

    Results are returned in pages.
    Use next_offset from the previous result to retrieve
    the next page.

    Do not add LIMIT or OFFSET to the SQL query.
    """

    return execute_readonly_query(
        query=query,
        offset=offset,
        page_size=page_size
    )


@mcp.tool()
def list_verified_queries():
    """
    List verified queries with their descriptions,
    expected outputs, and required parameters.
    """

    return query_manager.list_query_details()


@mcp.tool()
def run_verified_query(
    query_id: str,
    parameters: dict
):
    """
    Execute a predefined and validated SQL query.

    Provide the query ID and its required parameters.
    The query template and parameters are validated
    before execution.
    """

    prepared_query = query_manager.prepare_query(
        query_id=query_id,
        parameters=parameters
    )

    return execute_verified_query(
        query=prepared_query["sql"],
        parameters=prepared_query["parameters"]
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")