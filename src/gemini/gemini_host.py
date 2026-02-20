import asyncio
import os
from pathlib import Path
import google.generativeai as genai
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# 0. Const configuration
PROJECT_ROOT = Path(__file__).parent.parent.parent.absolute()
PYTHON_EXECUTABLE = PROJECT_ROOT / ".venv" / "bin" / "python"
SERVER_SCRIPT = PROJECT_ROOT / "src" / "server" / "server.py"
SRC_PATH = PROJECT_ROOT / "src"

GEMINI_MODEL = 'gemini-2.5-flash'  # Choose your desired Gemini model here

# 1. Configuration
API_KEY = "ENTER_YOUR_KEY"
genai.configure(api_key=API_KEY)

async def ainput(prompt: str) -> str:
    """Non-blocking input to keep the event loop alive."""
    return await asyncio.to_thread(input, prompt)

async def run_gemini_mcp():
    server_params = StdioServerParameters(
        command=str(PYTHON_EXECUTABLE),
        args=[str(SERVER_SCRIPT)],
        env={**os.environ, "PYTHONPATH": str(SRC_PATH)}
    )

    print("[System] Connecting to local MCP server...")

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as mcp_session:
            await mcp_session.initialize()
            
            # 2. Map MCP tools to Gemini
            mcp_tools = await mcp_session.list_tools()
            gemini_tools = [{"function_declarations": [
                {"name": t.name, "description": t.description, "parameters": t.inputSchema}
                for t in mcp_tools.tools
            ]}]

            # 3. Model Setup
            model = genai.GenerativeModel(
                model_name=GEMINI_MODEL,
                tools=gemini_tools
            )
            
            # Manual history management for maximum stability
            history = []

            print(f"[System] Linked! Gemini sees: {[t.name for t in mcp_tools.tools]}")
            print("[System] Ready. (Type 'q' to quit)\n")

            while True:
                user_text = await ainput("You > ")
                if user_text.lower() in ["q", "exit"]: break

                history.append({"role": "user", "parts": [user_text]})

                try:
                    # Step 4: Generate Content (The Turn-based loop)
                    while True:
                        response = await model.generate_content_async(history)
                        
                        # Add model response to history
                        history.append(response.candidates[0].content)
                        
                        part = response.candidates[0].content.parts[0]
                        
                        if part.function_call:
                            call = part.function_call
                            print(f"[*] Gemini calls: {call.name}")

                            # Execute local tool
                            tool_result = await mcp_session.call_tool(call.name, dict(call.args))
                            result_text = tool_result.content[0].text
                            print(f"[*] Tool Result: {result_text}")

                            # FEEDBACK TO HISTORY (FIXED)
                            # We use a dictionary structure instead of trying to find the Part class
                            history.append({
                                "role": "function",
                                "parts": [{
                                    "function_response": {
                                        "name": call.name,
                                        "response": {"result": result_text}
                                    }
                                }]
                            })
                            # Continue the loop to let Gemini generate the final summary
                            continue
                        
                        # If no more function calls, print the final text
                        if response.text:
                            print(f"\nGemini > {response.text}")
                        break

                except Exception as e:
                    print(f"\n[Error] {e}")
                    # If it's an ExceptionGroup (TaskGroup error), try to see inside
                    if hasattr(e, 'exceptions'):
                        for sub_e in e.exceptions:
                            print(f"  --> Sub-exception: {sub_e}")

if __name__ == "__main__":
    try:
        asyncio.run(run_gemini_mcp())
    except KeyboardInterrupt:
        print("\n[System] Shutdown.")
    except Exception as e:
        print(f"\n[Fatal] {e}")
