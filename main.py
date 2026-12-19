
import asyncio
import utils

from agent.core.llm_client import OllamaClient
from agent.agents.network_agent import NetworkAgent
from mcp_client.client import MCPClient
from agent.orchestration.runner import AgentRunner
from utils.text_utils import format_persian_text


async def main():

    # Initialize the Ollama client
    llm_client = OllamaClient(model="qwen3.5:4b")

    # Check Ollama connection and model availability
    if not llm_client.check_connection():
        raise RuntimeError(
            "Ollama is not available or the requested model is not installed."
        )

    print("Ollama connection established.")

    # Initialize the Network Agent
    agent = NetworkAgent(llm_client=llm_client)

    # Initialize the MCP Client
    mcp_client = MCPClient()

    # Create the Agent Runner
    runner = AgentRunner(
        agent=agent,
        mcp_client=mcp_client
    )

    try:
        # Connect to the MCP Server and retrieve available tools
        tools = await runner.initialize()

        # Database check
        # result = await runner.execute_tool(
        #     "get_database_schema", {}
        #     )

        # for item in result.content:
        #     if hasattr(item, "text"):
        #         print(item.text)

        print("\nAgent initialized successfully.")
        print(f"Available tools: {len(tools)}")
        print("\nNetwork Agent is ready.")
        print("Type 'exit' or 'quit' to stop.\n")

        # Start the interactive conversation
        while True:

            user_message = input("You: ").strip()

            if user_message.lower() in ["exit", "quit"]:
                break

            if not user_message:
                continue

            try:
                # Process the user request
                response = await runner.run(user_message)

                print(f"\nNetwork Agent: {response}\n")
                # print(f"\nNetwork Agent: {print(format_persian_text(response))}\n")

            except Exception as error:
                print(f"\nError: {error}\n")

    finally:
        # Close the MCP connection
        await runner.shutdown()

        print("\nNetwork Agent stopped.")


if __name__ == "__main__":
    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        print("\nApplication interrupted by user.")
