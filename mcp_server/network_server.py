from mcp.server.fastmcp import FastMCP
from mcp_server.api_client import ScenarioAPIClient


mcp = FastMCP("Network Server")
api = ScenarioAPIClient("http://127.0.0.1:8000")


@mcp.tool()
def get_all_scenarios():
    """Get all available scenarios."""
    return api.get_all_scenarios()


@mcp.tool()
def get_scenario(scenario_id: int):
    """Get details of a specific scenario."""
    return api.get_scenario(scenario_id)


@mcp.tool()
def get_scenario_metrics(scenario_id: int):
    """Get metrics of a specific scenario."""
    return api.get_scenario_metrics(scenario_id)


@mcp.tool()
def get_scenario_assumptions(scenario_id: int):
    """Get assumptions, risks, and dependencies of a scenario."""
    return api.get_scenario_assumptions(scenario_id)


@mcp.tool()
def get_scenario_analysis(scenario_id: int):
    """Get financial analysis of a specific scenario."""
    return api.get_scenario_analysis(scenario_id)


if __name__ == "__main__":
    mcp.run(transport="stdio")