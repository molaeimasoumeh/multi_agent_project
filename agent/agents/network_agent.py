from agent.core.prompts import NETWORK_AGENT_SYSTEM_PROMPT
from agent.core.llm_client import OllamaClient
# from mcp_client.client import MCPClient


class NetworkAgent:

    def __init__(self, llm_client: OllamaClient):
        self.llm_client = llm_client
        # self.mcp_client = MCPClient
        self.system_prompt = NETWORK_AGENT_SYSTEM_PROMPT


    # def build_messages(self, user_message: str, database_schema: str) -> list[dict]:
    #     return [
    #         {
    #             "role": "system",
    #             "content": f"""{self.system_prompt}
    #             Database Schema and Data Dictionary:
    #             {database_schema}"""
    #         },
    #         {
    #             "role": "user",
    #             "content": user_message
    #         }
    #     ]


    def build_system_message(self, database_schema: str) -> dict:
        return {
            "role": "system",
            "content": f"""{self.system_prompt}
                        Database Schema and Data Dictionary:
                        {database_schema}"""
        }

    
    # def build_messages(self, user_message: str, database_schema: str) -> list[dict]:
    #     return [
    #         {
    #             "role": "system",
    #             "content": self.system_prompt, 
    #             "database_schema": database_schema
    #         },
    #         {
    #             "role": "user",
    #             "content": user_message,
    #             "database_schema": database_schema
    #         }
    #     ]

    
    # def process_request(self, messages: list[dict]):
    #     return self.llm_client.process_request(messages)


    def interpret_response(self, formatted_response: dict):

        if formatted_response["type"] == "tool_call":

            tool_call = formatted_response["tool_calls"][0]

            return {
                "type": "tool_call",
                "tool_name": tool_call["function"]["name"],
                "arguments": tool_call["function"]["arguments"]
            }

        return {
            "type": "final_answer",
            "content": formatted_response["content"]
        }



    
        