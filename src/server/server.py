import asyncio
import sys
from mcp.server.models import InitializationOptions
import mcp.types as types
from mcp.server import NotificationOptions, Server
from mcp.server.stdio import stdio_server

# 1. Initialize the Server with an English name
server = Server("home-inventory-poc")

# 2. Mock Database with all English keys and values
MOCK_DB = {
    "milk": {"qty": 1, "expiry": "2026-02-20"},
    "egg": {"qty": 12, "expiry": "2026-03-01"}
}

@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    """Declare available tools to the Agent"""
    return [
        types.Tool(
            name="get_inventory_status",
            description="Check the remaining quantity and expiry date of a specific household item",
            inputSchema={
                "type": "object",
                "properties": {
                    "item_name": {
                        "type": "string", 
                        "description": "The name of the item, e.g., milk, egg"
                    }
                },
                "required": ["item_name"],
            },
        )
    ]

@server.call_tool()
async def handle_call_tool(
    name: str, arguments: dict | None
) -> list[types.TextContent]:
    """Process the tool execution logic"""
    if name == "get_inventory_status":
        item = arguments.get("item_name", "").lower()
        data = MOCK_DB.get(item)
        
        if data:
            result = f"Inventory: {data['qty']} unit(s) of {item}, expires on {data['expiry']}."
        else:
            result = f"Sorry, {item} was not found in the inventory."
        
        return [types.TextContent(type="text", text=result)]
    
    raise ValueError(f"Tool not found: {name}")

async def main():
    # Note: Use stdio_server for communication. 
    # Ensure no 'print' statements are used outside this context.
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="home-inventory",
                server_version="0.1.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )

if __name__ == "__main__":
    # Ensure stdout is flushed and encoding is handled if necessary
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass