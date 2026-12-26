
import asyncio
import json
import time

from agent.agents.network_agent import NetworkAgent
from mcp_client.client import MCPClient


class AgentRunner:

    MAX_HISTORY_TURNS = 2

    def __init__(
        self,
        agent: NetworkAgent,
        mcp_client: MCPClient,
        max_iterations: int = 10
    ):
        self.agent = agent
        self.mcp_client = mcp_client
        self.tools = []
        self.max_iterations = max_iterations
        self.database_schema = ""
        self.messages = []

    def _trim_history(self):
        """
        Keep the system message and the most recent user turns.
        This method is called only before starting a new request.
        """

        if not self.messages:
            return

        system_message = self.messages[0]
        conversation = self.messages[1:]

        user_positions = [
            index
            for index, message in enumerate(conversation)
            if message.get("role") == "user"
        ]

        if len(user_positions) <= self.MAX_HISTORY_TURNS:
            return

        start_position = user_positions[-self.MAX_HISTORY_TURNS]

        self.messages = (
            [system_message]
            + conversation[start_position:]
        )

    def _serialize_content(self, content):
        """Convert structured or text content into a complete string."""

        if isinstance(content, str):
            return content

        return json.dumps(
            content,
            ensure_ascii=False,
            default=str
        )

    def _format_tool_result(self, tool_result):
        """
        Preserve the complete MCP tool result.
        No character-based truncation is performed.
        """

        structured_content = getattr(
            tool_result,
            "structuredContent",
            None
        )

        if structured_content is not None:
            result = structured_content

        else:
            text_items = [
                item.text
                for item in (tool_result.content or [])
                if hasattr(item, "text")
            ]

            result = "\n".join(text_items)

        return self._serialize_content(result)

    def _format_tool_error(self, tool_result, tool_name):
        """Extract the actual error returned by the MCP server."""

        text_items = [
            item.text
            for item in (getattr(tool_result, "content", None) or [])
            if hasattr(item, "text")
        ]

        error_details = "\n".join(text_items).strip()

        if not error_details:
            structured_content = getattr(
                tool_result,
                "structuredContent",
                None
            )

            if structured_content is not None:
                error_details = self._serialize_content(
                    structured_content
                )

        if not error_details:
            error_details = "The MCP server did not provide error details."

        return (
            f"Tool execution failed: {tool_name}\n"
            f"Error details:\n{error_details}"
        )

    async def initialize(self):

        await self.mcp_client.connect()

        try:
            resource_uri = "network://database/schema"

            resource = await self.mcp_client.read_resource(
                resource_uri
            )

            self.database_schema = "\n".join(
                item.text
                for item in resource.contents
                if hasattr(item, "text")
            )

            self.messages = [
                self.agent.build_system_message(
                    self.database_schema
                )
            ]

            mcp_tools = await self.mcp_client.list_tools()

            self.tools = self.agent.llm_client.format_tools(
                mcp_tools.tools
            )

            return self.tools

        except Exception:
            await self.mcp_client.disconnect()
            raise

    async def execute_tool(
        self,
        tool_name: str,
        arguments: dict
    ):
        """Execute an MCP tool."""

        return await self.mcp_client.call_tool(
            tool_name,
            arguments
        )

    async def _process_llm_request(self):
        """
        Run the synchronous Ollama request in a worker thread.
        This prevents blocking the async event loop.
        """

        return await asyncio.to_thread(
            self.agent.llm_client.process_request,
            messages=self.messages,
            tools=self.tools
        )

    async def run(self, user_message: str):

        if not self.tools:
            raise RuntimeError(
                "AgentRunner is not initialized. "
                "Call initialize() first."
            )

        total_start = time.perf_counter()

        self.messages.append({
            "role": "user",
            "content": user_message
        })

        # Trim old conversation only before processing a new request.
        self._trim_history()

        for iteration in range(self.max_iterations):

            print("\n--- Context Debug ---")
            print("Iteration:", iteration + 1)
            print("Total messages:", len(self.messages))

            total_characters = sum(
                len(str(message.get("content", "")))
                for message in self.messages
            )

            print("Total message characters:", total_characters)

            for index, message in enumerate(self.messages):
                print(
                    f"Message {index} | "
                    f"Role: {message.get('role')} | "
                    f"Characters: "
                    f"{len(str(message.get('content', '')))}"
                )

            print("Tools characters:", len(str(self.tools)))
            print("---------------------\n")

            llm_start = time.perf_counter()

            response = await self._process_llm_request()

            llm_time = time.perf_counter() - llm_start

            print(
                f"LLM processing time: {llm_time:.2f} seconds"
            )

            formatted_response = (
                self.agent.llm_client.format_response(response)
            )

            interpreted_response = (
                self.agent.interpret_response(formatted_response)
            )

            if interpreted_response["type"] == "final_answer":

                self.messages.append(response["message"])

                total_time = time.perf_counter() - total_start

                print(
                    f"Final answer generation time: "
                    f"{llm_time:.2f} seconds"
                )

                print(
                    f"Total agent execution time: "
                    f"{total_time:.2f} seconds"
                )

                return interpreted_response["content"]

            # Preserve the assistant message containing tool calls.
            self.messages.append(response["message"])

            tool_calls = interpreted_response["tool_calls"]

            for tool_call in tool_calls:

                tool_name = tool_call["tool_name"]
                arguments = tool_call["arguments"]

                print("Tool name:", tool_name)
                print("Tool arguments:", arguments)

                tool_start = time.perf_counter()

                try:
                    tool_result = await self.execute_tool(
                        tool_name,
                        arguments
                    )

                    tool_time = time.perf_counter() - tool_start

                    print(
                        f"MCP tool execution time: "
                        f"{tool_time:.2f} seconds"
                    )

                    if getattr(tool_result, "isError", False):

                        result_content = self._format_tool_error(
                            tool_result,
                            tool_name
                        )

                    else:

                        result_content = self._format_tool_result(
                            tool_result
                        )

                except Exception as error:

                    tool_time = time.perf_counter() - tool_start

                    print(
                        f"Tool execution failed after "
                        f"{tool_time:.2f} seconds: {error}"
                    )

                    result_content = (
                        f"Tool execution failed: {tool_name}\n"
                        f"Error details: {str(error)}"
                    )

                # Identify which tool produced this result.
                self.messages.append({
                    "role": "tool",
                    "name": tool_name,
                    "content": result_content
                })

        raise RuntimeError(
            f"Maximum agent iterations reached: "
            f"{self.max_iterations}. "
            "The agent did not produce a final answer."
        )

    async def shutdown(self):

        await self.mcp_client.disconnect()
        self.tools = []
