import asyncio
from mcp.server.models import InitializationOptions
import mcp.types as types
from mcp.server import NotificationOptions, Server
from mcp.server.stdio import stdio_server

# --- Import your business logic ---
from database.inventory_db_operator import get_inventory_items_by_name
from database.common.connection import DatabaseConnectionPool

# 1. Initialize the Server
server = Server("home-inventory-poc")

@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    """Declare available tools to the Agent"""
    return [
        types.Tool(
            name="get_inventory_item",
            description="Retrieve details of a specific household item from the database, including quantity, category, and storage location.",
            inputSchema={
                "type": "object",
                "properties": {
                    "item_name": {
                        "type": "string", 
                        "description": "The name of the item to search for, e.g., 'tangelo', 'milk'"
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
    if name == "get_inventory_item":
        if not arguments:
            raise ValueError("Missing arguments")
            
        item_name = arguments.get("item_name")
        
        try:
            # Execute database read operation
            item = get_inventory_items_by_name(item_name)
            
            if item:
                # Construct the success response for Gemini
                response_text = (
                    f"Found {item.item_name} in {item.storage_location or 'unknown location'}.\n"
                    f"Quantity: {item.quantity} {item.unit}\n"
                    f"Category: {item.category}\n"
                    f"Expiry Date: {item.expiry_date or 'N/A'}"
                )
            else:
                response_text = f"The item '{item_name}' was not found in the inventory database."
                
            return [types.TextContent(type="text", text=response_text)]
            
        except Exception as e:
            # Return the error message as text content so the Agent knows what went wrong
            return [types.TextContent(type="text", text=f"Error accessing database: {str(e)}")]
    
    raise ValueError(f"Tool not found: {name}")

async def main():
    # Initialize the connection pool at startup
    DatabaseConnectionPool.initialize()
    
    try:
        # Use stdio_server for communication. 
        # Warning: Avoid using 'print' statements in underlying functions as they interfere with stdio.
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
    finally:
        # Ensure connections are closed gracefully on exit
        DatabaseConnectionPool.close_all_connections()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass