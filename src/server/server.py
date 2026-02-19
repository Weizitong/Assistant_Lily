import asyncio
from mcp.server.models import InitializationOptions
import mcp.types as types
from mcp.server import NotificationOptions, Server
from mcp.server.stdio import stdio_server

# Define the server instance
server = Server("home-inventory-poc")

# Mock DB
MOCK_DB = {
    "milk": {"qty": 1, "expiry": "2026-02-20"},
    "egg": {"qty": 12, "expiry": "2026-03-01"}
}

@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    """List tools metadata to Agent"""
    return [
        types.Tool(
            name="get_inventory_status",
            description="Check home inventories. This tool will list all in-stock groceries, drinks, etc",
            inputSchema={
                "type": "object",
                "properties": {
                    "item_name": {"type": "string", "description": "Inventories' names，e.,g. milk, egg"}
                },
                "required": ["item_name"],
            },
        )
    ]

@server.call_tool()
async def handle_call_tool(
    name: str, arguments: dict | None
) -> list[types.TextContent]:
    """Invocation processor"""
    if name == "get_inventory_status":
        item = arguments.get("item_name", "").lower()
        data = MOCK_DB.get(item)
        if data:
            result = f"Currently in-stock inventories: {data['qty']} of {item}，will be expired on {data['expiry']}."
        else:
            result = f"Sry, there is no {item}."
        
        return [types.TextContent(type="text", text=result)]
    raise ValueError(f"Tool not found: {name}")

async def main():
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
    asyncio.run(main())
