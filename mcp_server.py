from mcp.server.fastmcp import FastMCP
from datetime import datetime

# Create the MCP server
app = FastMCP("Simple Greeting Server")

from mcp.server.fastmcp import FastMCP
from datetime import datetime
import asyncio

# Create the MCP server
app = FastMCP("Simple Greeting Server")

@app.tool()
def greeting(name: str) -> str:
    """This functon is used when you need to greet someone by name"""
    return f"Aloha, {name}! Nice to meet you! 🤙"

@app.tool()
def time_please() -> str:
    """Use the function to get the exact current time"""
    return f"The current time is: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"






if __name__ == '__main__':
    print("MCP Server tools defined and starting!")    
    
    app.run()  # This runs the stdio transport

