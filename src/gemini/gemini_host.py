import asyncio
import os
from pathlib import Path
from google import genai
from google.genai import types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from dotenv import load_dotenv

# Load .env file for environment variables (like API keys)
load_dotenv()

# 1. Path configurations for the local MCP server
PROJECT_ROOT = Path(__file__).parent.parent.parent.absolute()
PYTHON_EXECUTABLE = PROJECT_ROOT / ".venv" / "bin" / "python"
SERVER_SCRIPT = PROJECT_ROOT / "src" / "server" / "server.py"
SRC_PATH = PROJECT_ROOT / "src"

GEMINI_MODEL = 'gemini-2.5-flash'

# 2. Initialize Gemini Client
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

async def ainput(prompt: str) -> str:
    """Non-blocking input to keep the event loop active"""
    return await asyncio.to_thread(input, prompt)

async def run_gemini_mcp():
    # MCP server startup parameters
    server_params = StdioServerParameters(
        command=str(PYTHON_EXECUTABLE),
        args=[str(SERVER_SCRIPT)],
        env={**os.environ, "PYTHONPATH": str(SRC_PATH)}
    )

    print("Connecting to local MCP servers...")

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as mcp_session:
            await mcp_session.initialize()
            
            # 3. Fetch and convert MCP tools
            mcp_tools = await mcp_session.list_tools()
            # The new SDK supports directly passing a list of function definitions
            available_tools = [
                {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.inputSchema
                } for t in mcp_tools.tools
            ]

            # 4. Establish a Gemini chat session with tool access
            chat = client.chats.create(
                model=GEMINI_MODEL,
                config=types.GenerateContentConfig(
                    tools=[{"function_declarations": available_tools}]
                )
            )

            print(f"[System] Connection established! Gemini available tools: {[t.name for t in mcp_tools.tools]}")
            print("[System] Ready (type 'q' to quit)\n")

            while True:
                user_text = await ainput("You > ")
                if user_text.lower() in ["q", "exit"]: 
                    break

                try:
                    # Use the new SDK's send logic
                    response = chat.send_message(user_text)

                    # Handle the model's "thought process" (including possible multiple tool calls)
                    while response.candidates[0].content.parts[0].function_call:
                        call = response.candidates[0].content.parts[0].function_call
                        print(f"[*] Gemini calling tool: {call.name}")

                        # Execute local MCP tool
                        tool_result = await mcp_session.call_tool(call.name, dict(call.args))
                        result_text = tool_result.content[0].text
                        print(f"[*] Tool returned result: {result_text}")

                        # Feed the result back to the model and continue generation
                        response = chat.send_message(
                            types.Part.from_function_response(
                                name=call.name,
                                response={"result": result_text}
                            )
                        )

                    if response.text:
                        print(f"\nGemini > {response.text}")

                except Exception as e:
                    print(f"\n[Error] {e}")

def main():
    """Explicit entry point for project.scripts"""
    try:
        asyncio.run(run_gemini_mcp())
    except KeyboardInterrupt:
        print("\n[System] Shutting down safely.")
    except Exception as e:
        print(f"\n[Fatal Error] {e}")

if __name__ == "__main__":
    main()