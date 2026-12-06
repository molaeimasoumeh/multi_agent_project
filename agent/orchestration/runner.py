from agent.agents.network_agent import NetworkAgent
from mcp_client.client import MCPClient


class AgentRunner:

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

    async def initialize(self):
        # Connect to the MCP Server
        await self.mcp_client.connect()

        try:
            # Retrieve available MCP tools
            mcp_tools = await self.mcp_client.list_tools()

            # Convert MCP tools into the LLM-compatible format
            self.tools = self.agent.llm_client.format_tools(
                mcp_tools.tools
            )

            return self.tools

        except Exception:
            # Close the MCP connection if initialization fails
            await self.mcp_client.disconnect()
            raise

    async def run(self, user_message: str):

        if not self.tools:
            raise RuntimeError(
                "AgentRunner is not initialized. Call initialize() first."
            )

        # Build the conversation messages
        messages = self.agent.build_messages(user_message)

        # Start the agent execution loop
        for _ in range(self.max_iterations):

            # Send the request to the LLM
            response = self.agent.llm_client.process_request(
                messages=messages,
                tools=self.tools
            )

            # Format and interpret the model response
            formatted_response = (
                self.agent.llm_client.format_response(response)
            )

            interpreted_response = (
                self.agent.interpret_response(formatted_response)
            )

            # Return the final answer if no tool call is requested
            if interpreted_response["type"] == "final_answer":
                return interpreted_response["content"]

            # Execute the requested tool
            tool_result = await self.execute_tool(
                interpreted_response["tool_name"],
                interpreted_response["arguments"]
            )

            # Check whether tool execution failed
            if tool_result.isError:
                raise RuntimeError(
                    f"Tool execution failed: "
                    f"{interpreted_response['tool_name']}"
                )

            # Extract the tool result content
            result_content = [
                item.text
                for item in tool_result.content
                if hasattr(item, "text")
            ]

            # Add the assistant tool call to the conversation history
            messages.append(response["message"])

            # Add the tool execution result to the conversation history
            messages.append({
                "role": "tool",
                "content": "\n".join(result_content)
            })

        raise RuntimeError(
            f"Maximum agent iterations reached: {self.max_iterations}"
        )

    async def execute_tool(
        self,
        tool_name: str,
        arguments: dict
    ):

        # Execute the requested tool through the MCP Client
        result = await self.mcp_client.call_tool(
            tool_name,
            arguments
        )

        return result

    async def shutdown(self):

        # Close the MCP connection
        await self.mcp_client.disconnect()
        self.tools = []
