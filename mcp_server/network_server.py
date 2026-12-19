import json

from mcp.server.fastmcp import FastMCP
from mcp_server.api_client import ScenarioAPIClient
from mcp_server.database_tools import (
    get_allowed_database_schema, 
    execute_readonly_query
)


mcp = FastMCP("Network Server")
api = ScenarioAPIClient("http://127.0.0.1:8000")


# @mcp.tool()
# def get_all_scenarios():
#     """Get all available scenarios."""
#     return api.get_all_scenarios()


# @mcp.tool()
# def get_scenario(scenario_id: int):
#     """Get details of a specific scenario."""
#     return api.get_scenario(scenario_id)


# @mcp.tool()
# def get_scenario_metrics(scenario_id: int):
#     """Get metrics of a specific scenario."""
#     return api.get_scenario_metrics(scenario_id)


# @mcp.tool()
# def get_scenario_assumptions(scenario_id: int):
#     """Get assumptions, risks, and dependencies of a scenario."""
#     return api.get_scenario_assumptions(scenario_id)


# @mcp.tool()
# def get_scenario_analysis(scenario_id: int):
#     """Get financial analysis of a specific scenario."""
#     return api.get_scenario_analysis(scenario_id)


# @mcp.tool()
# def get_table_schema_tool(table_name: str):
#     """Get the schema of a specific database table."""
#     return get_table_schema(table_name)

# @mcp.tool()
# def get_database_schema():
#     """Get the schema of the database, including tables, views, and columns."""
#     return get_full_database_schema()


@mcp.resource("network://database/schema")
def database_schema_resource() -> str:
    """Provides database schema and data dictionary for internal agent context."""

    schema = get_allowed_database_schema()

    return json.dumps(schema, ensure_ascii=False, indent=2)


@mcp.tool()
def run_database_query(query: str):
    """Execute a read-only SQL query against the network database."""
    return execute_readonly_query(query)


if __name__ == "__main__":
    mcp.run(transport="stdio")
