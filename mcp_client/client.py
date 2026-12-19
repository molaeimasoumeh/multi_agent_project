import sys
from contextlib import AsyncExitStack
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

class MCPClient:
    def __init__(self):
        self.server_params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "mcp_server.network_server"]
        )

        self.exit_stack = AsyncExitStack()
        self.session = None

    async def connect(self):
        if self.session is not None:
            return
        
        self.exit_stack = AsyncExitStack()
            
        # Start the MCP Server and establish communication
        read, write = await self.exit_stack.enter_async_context(
            stdio_client(self.server_params)
        )
            
        # Create an MCP session
        self.session = await self.exit_stack.enter_async_context(
            ClientSession(read, write)
        )

        # Initialize the connection
        await self.session.initialize()
        
                
    async def list_tools(self):
        if self.session is None:
            raise RuntimeError("MCP client is not connected.")
        return await self.session.list_tools()
    
                
    async def call_tool(self, tool_name: str, arguments: dict):
        if self.session is None:
            raise RuntimeError("MCP client is not connected.")
        return await self.session.call_tool(
            tool_name,
            arguments = arguments
        )


    async def read_resource(self, url: str):
        if self.session is None:
            raise RuntimeError("MCP client is not connected.")
        
        return await self.session.read_resource(url)
                    
    async def disconnect(self):
        await self.exit_stack.aclose()
        self.session = None

