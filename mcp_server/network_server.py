from mcp.server.fastmcp import FastMCP

from mcp_server.database_tools import (
    get_allowed_database_schema,
    execute_readonly_query,
)

from mcp_server.query_templates import QueryTemplateManager


mcp = FastMCP("Network Server")

query_manager = QueryTemplateManager()


@mcp.tool()
def get_database_schema():
    """
    Retrieve the schema and data dictionary
    for the allowed database tables.

    Use this tool when table or column information
    is not already available.
    """
    return get_allowed_database_schema()


@mcp.tool()
def run_database_query(
    query: str,
    offset: int = 0,
    page_size: int = 100
):
    """
    Execute a read-only SQL query against the network database.

    Generate SQL based on the user's request and the available
    database schema.

    Do not include LIMIT or OFFSET in the SQL query.
    Use next_offset to retrieve additional result pages.
    """
    return execute_readonly_query(
        query=query,
        offset=offset,
        page_size=page_size
    )


@mcp.tool()
def list_verified_queries():
    """
    Retrieve verified SQL query examples.

    Use these examples to understand existing query patterns,
    business calculations, and database relationships.

    Adapt the examples when generating SQL for the user's request.
    Do not assume an example directly answers every question.
    """
    return query_manager.list_query_details()



# @mcp.tool()
# def run_verified_query(
#     query_id: str,
#     parameters: dict
# ):
#     """
#     Execute a predefined SQL query after validating
#     its query ID and required parameters.

#     Prefer this tool whenever a verified query
#     can answer the user's request.
#     """
#     prepared_query = query_manager.prepare_query(
#         query_id=query_id,
#         parameters=parameters
#     )

#     return execute_verified_query(
#         query=prepared_query["sql"],
#         parameters=prepared_query["parameters"]
#     )


if __name__ == "__main__":
    mcp.run(transport="stdio")
