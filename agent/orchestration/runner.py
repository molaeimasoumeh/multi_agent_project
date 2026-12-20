
from agent.agents.network_agent import NetworkAgent
from mcp_client.client import MCPClient
import time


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
        self.database_schema: str = ""
        self.messages = []

    async def initialize(self):
        # Connect to the MCP Server
        await self.mcp_client.connect()

        try:
            # Read database schema and data dictionary from MCP Resource
            resource_uri = "network://database/schema"
            resource = await self.mcp_client.read_resource(resource_uri)

            self.database_schema = "\n".join(
                item.text
                for item in resource.contents
                if hasattr(item, "text")
            )

            # Initialize conversation history with the system message
            self.messages = [
                self.agent.build_system_message(self.database_schema)
            ]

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

        total_start = time.perf_counter()

        # Add the new user message to conversation history
        self.messages.append({
            "role": "user",
            "content": user_message
        })

        # Start the agent execution loop
        for _ in range(self.max_iterations):

            # Display conversation context information
            print("\n--- Context Debug ---")

            print("Total messages:", len(self.messages))

            total_characters = sum(
                len(str(message.get("content", "")))
                for message in self.messages
            )

            print("Total message characters:", total_characters)

            for index, message in enumerate(self.messages):
                content = message.get("content", "")

                print(
                    f"Message {index} | "
                    f"Role: {message.get('role')} | "
                    f"Characters: {len(str(content))}"
                )

            print("Tools characters:", len(str(self.tools)))

            print("---------------------\n")

            llm_start = time.perf_counter()

            # Send the conversation history to the LLM
            response = self.agent.llm_client.process_request(
                messages=self.messages,
                tools=self.tools
            )

            llm_time = time.perf_counter() - llm_start
            print(f"LLM processing time: {llm_time:.2f} seconds")

            # Format and interpret the model response
            formatted_response = (
                self.agent.llm_client.format_response(response)
            )

            interpreted_response = (
                self.agent.interpret_response(formatted_response)
            )

            # Return the final answer if no tool call is requested
            if interpreted_response["type"] == "final_answer":

                # Save the assistant response in conversation history
                self.messages.append(response["message"])

                print(
                    f"Final answer generation time: {llm_time:.2f} seconds"
                )

                total_time = time.perf_counter() - total_start
                print(
                    f"Total agent execution time: {total_time:.2f} seconds"
                )

                return interpreted_response["content"]

            # Measure MCP tool execution time
            tool_start = time.perf_counter()

            # Execute the requested tool
            tool_result = await self.execute_tool(
                interpreted_response["tool_name"],
                interpreted_response["arguments"]
            )

            print("Tool name:", interpreted_response["tool_name"])
            print("Tool arguments:", interpreted_response["arguments"])

            tool_time = time.perf_counter() - tool_start
            print(
                f"MCP tool execution time: {tool_time:.2f} seconds"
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

            # Add the assistant tool call to conversation history
            self.messages.append(response["message"])

            # Add the tool execution result to conversation history
            self.messages.append({
                "role": "tool",
                "content": "\n".join(result_content)
            })

        raise RuntimeError(
            f"Maximum agent iterations reached: {self.max_iterations}"
        )

    async def execute_tool(self, tool_name: str, arguments: dict):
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
