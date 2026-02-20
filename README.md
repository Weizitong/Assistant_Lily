# 🏠 Home-MCP-Inventory-Agent

An intelligent home inventory assistant powered by **Google Gemini 2.5 Flash** and the **Model Context Protocol (MCP)**. This project enables a Large Language Model to interact directly with your local system to manage and query home inventory data.

## 🚀 Overview

This repository bridges the gap between Cloud AI (Gemini) and Local Data (WSL/MacOS). It uses a custom MCP server to expose local tools (like inventory checks) to the Gemini model, allowing for natural language interactions with real-time local state.

### Key Features
- **MCP Integration**: Fully compliant with the Model Context Protocol.
- **Cross-Platform**: Optimized for both **Windows (WSL2)** and **macOS**.
- **Robust Tool Calling**: Manual loop-handling for stable function calling, bypassing common SDK TaskGroup errors.
- **Modern Python**: Managed by `uv` for lightning-fast, reproducible environments.

---

## 🛠️ Project Structure

```text
home-mcp-server/
├── .venv/               # Virtual environment (auto-generated)
├── src/
│   ├── server/
│   │   └── server.py    # The MCP Server (Local Tools logic)
│   └── gemini/
│       └── gemini_host.py # The Orchestrator (Gemini API Client)
├── pyproject.toml       # Dependencies & Project Metadata
└── README.md
⚙️ Setup & Installation
1. Prerequisites
Python 3.11+

uv: The fastest Python package manager. Install it here.

Google Gemini API Key: Get it from Google AI Studio.

2. Clone and Initialize
Bash
# Clone the repository
git clone <your-repo-url>
cd home-mcp-server

# Synchronize dependencies (creates .venv automatically)
uv sync
3. Environment Variables
Set your API key in your terminal session:

Bash
# For macOS or WSL/Linux
export GOOGLE_API_KEY='your_actual_api_key_here'
🏃 Usage
Run the Gemini Host script. It will automatically spin up the local MCP server and establish a secure link.

Bash
uv run python src/gemini/gemini_host.py
Example Commands:
"Check the status of milk."

"When does the milk expire?"

"What items do I have in my inventory?"

🏗️ Technical Retrospective (Dev Notes)
Why we use asyncio.to_thread?
Standard input() blocks the Python Event Loop. In a TaskGroup-based SDK like Gemini's, this causes heartbeat timeouts. We use a non-blocking input wrapper to keep the connection alive while waiting for user typing.

Handshake Logic
We utilize a manual while loop to process function_call parts. This ensures maximum stability and clear visibility into when Gemini is "thinking" vs. when the local "tool" is executing.

Cross-Platform Pathing
The gemini_host.py uses pathlib to dynamically locate the .venv and server.py based on the project root, ensuring seamless operation for developers on different OS environments.

🤝 Contributors
@weizitong (WSL System Architect)

TODO!!!
@partner-name (MacOS Implementation)