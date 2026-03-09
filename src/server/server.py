import asyncio
import logging
from mcp.server.models import InitializationOptions
import mcp.types as types
from mcp.server import NotificationOptions, Server
from mcp.server.stdio import stdio_server

# --- Import your business logic ---
from database.inventory_db_operator import get_inventory_items_by_name
from database.common.connection import DatabaseConnectionPool

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 1. Initialize the Server
server = Server("home-inventory-poc")

@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    """Declare available tools to the Agent"""
    return [
        types.Tool(
            name="get_inventory_item",
            description=(
                "Search the household inventory database for an item by name. "
                "The input item_name MUST be translated into English before calling this tool. "
                "The search is semantic and may return the closest matching item even if the name is not exactly the same. "
                "If the returned item is not an exact match, use the similarity information to explain to the user that it is the closest match found. "
                "If multiple possible interpretations exist, clarify with the user before assuming the item."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "item_name": {
                        "type": "string",
                        "description": (
                            "Name of the item to search for in English. "
                            "If the user uses another language, translate it into English first. "
                            "Examples: 'milk', 'egg', 'tangelo', 'soy sauce'."
                        )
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
        logger.debug(f"Searching for item: {item_name}")
        
        try:
            # Execute database read operation
            result = get_inventory_items_by_name(item_name)
            
            if result and result[0]:
                items, is_strong_relationship = result
                
                if len(items) == 1:
                    item = items[0]
                    logger.info(f"Found unique item: {item.item_name}")
                    response_text = (
                        f"Found {item.item_name} in {item.storage_location or 'unknown location'}.\n"
                        f"Quantity: {item.quantity} {item.unit}\n"
                        f"Category: {item.category}\n"
                        f"Expiry Date: {item.expiry_date or 'N/A'}.\n"
                        f"Confidence: {'High' if is_strong_relationship else 'Low (Semantic Match)'}"
                    )
                
                else:
                    logger.info(f"Multiple items found ({len(items)}) for: {item_name}")
                    options_str = "\n".join([
                        f"- {it.item_name} (Location: {it.storage_location}, Qty: {it.quantity} {it.unit})" 
                        for it in items
                    ])
                    response_text = (
                        f"I found multiple items that might match '{item_name}':\n"
                        f"{options_str}\n\n"
                        "Please let me know which specific item you are referring to."
                    )
            
            else:
                logger.warning(f"Item not found in DB: {item_name}")
                response_text = f"The item '{item_name}' was not found in the inventory database."
                
            return [types.TextContent(type="text", text=response_text)]
            
        except Exception as e:
            logger.error(f"Error accessing database: {str(e)}", exc_info=True)
            # Return the error message as text content so the Agent knows what went wrong
            return [types.TextContent(type="text", text=f"Error accessing database: {str(e)}")]
    
    raise ValueError(f"Tool not found: {name}")

async def main():
    # Initialize the connection pool at startup
    logger.info("Initializing database connection pool")
    DatabaseConnectionPool.initialize()
    
    try:
        # Use stdio_server for communication.
        logger.info("Starting MCP server")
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
        logger.info("Closing database connections")
        DatabaseConnectionPool.close_all_connections()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Server shutting down")