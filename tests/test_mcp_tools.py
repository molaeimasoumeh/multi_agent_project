
import unittest

from mcp_client.client import MCPClient


class TestMCPClient(unittest.IsolatedAsyncioTestCase):

    async def test_connection(self):
        client = MCPClient()

        try:
            await client.connect()
            self.assertIsNotNone(client.session)
            print("\nMCP connection successful.")

        finally:
            await client.disconnect()

    async def test_list_tools(self):
        client = MCPClient()

        try:
            await client.connect()

            result = await client.list_tools()

            self.assertGreater(len(result.tools), 0)

            tool_names = [tool.name for tool in result.tools]
            print("\nAvailable tools:", tool_names)

        finally:
            await client.disconnect()

    async def test_call_tool(self):
        client = MCPClient()

        try:
            await client.connect()

            result = await client.call_tool(
                "get_all_scenarios",
                arguments={}
            )

            self.assertFalse(
                result.isError,
                msg=f"Tool execution failed: {result.content}"
            )

            self.assertGreater(len(result.content), 0)

            print("\nTool result:", result.content)

        finally:
            await client.disconnect()


if __name__ == "__main__":
    unittest.main()
