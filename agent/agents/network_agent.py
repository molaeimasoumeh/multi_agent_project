
from agent.core.prompts import NETWORK_AGENT_SYSTEM_PROMPT
from agent.core.llm_client import OllamaClient


class NetworkAgent:

    def __init__(self, llm_client: OllamaClient):
        self.llm_client = llm_client
        self.system_prompt = NETWORK_AGENT_SYSTEM_PROMPT

    def build_system_message(self, database_schema: str) -> dict:

        return {
            "role": "system",
            "content": (
                f"{self.system_prompt}\n\n"
                "Database Schema and Data Dictionary:\n"
                f"{database_schema}"
            )
        }

    def interpret_response(self, formatted_response: dict):

        if formatted_response["type"] == "tool_call":

            tool_calls = []

            for tool_call in formatted_response["tool_calls"]:

                function = tool_call["function"]

                tool_calls.append({
                    "tool_name": function["name"],
                    "arguments": function.get("arguments", {})
                })

            return {
                "type": "tool_call",
                "tool_calls": tool_calls
            }

        return {
            "type": "final_answer",
            "content": formatted_response.get("content", "")
        }
