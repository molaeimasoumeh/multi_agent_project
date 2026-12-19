from typing import TypedDict, Any


class AgentState(TypedDict):
    messages: list[dict[str, Any]]
    tool_results: list[dict[str, Any]]
    scenario_id: int | None
