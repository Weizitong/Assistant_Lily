# 🏠 Home-MCP-Inventory-Agent

An intelligent home inventory assistant powered by **Google Gemini** and the **Model Context Protocol (MCP)**.  
Now featuring **Semantic Search** capabilities using **PostgreSQL** and **pgvector** for seamless cross-lingual item mapping.

## 🚀 Overview

This repository bridges the gap between Cloud AI (Gemini) and Local Data (WSL/MacOS). By implementing a **Semantic Mapping Layer**, the agent understands that "牛奶" and "Milk" refer to the same entity, ensuring your inventory stays consistent regardless of the language used.

### Key Features
- **MCP Integration**: Fully compliant with the Model Context Protocol.
- **Semantic Inventory**: Powered by **pgvector** and **Gemini Text Embeddings (text-embedding-004)**.
- **Hybrid Storage**: PostgreSQL for structured metadata and Vector Space for semantic lookups.
- **Robust Tool Calling**: Manual loop-handling for stable function calling, bypassing common SDK TaskGroup errors.
- **Modern Python**: Managed by `uv` for lightning-fast, reproducible environments.

---

## 🛠️ Project Structure

```text
home-mcp-server/
├── src/
│   ├── server/
│   │   ├── server.py        # MCP Server (Tool Logic & SQL/Vector Queries)
│   │   └── schema.sql       # Database definitions & Vector indices
│   └── gemini/
│       └── gemini_host.py   # The Orchestrator (Gemini API Client)
├── pyproject.toml           # Dependencies (google-genai, psycopg2-binary, numpy)
└── README.md

```

---

## ⚙️ Setup & Installation

### 1. Prerequisites

* **Python 3.11+**
* **uv**: The fastest Python package manager. [Install it here](https://github.com/astral-sh/uv).
* **Docker**: For running the PostgreSQL + pgvector stack.
* **Google Gemini API Key**: Get it from [Google AI Studio](https://aistudio.google.com/).

### 2. Database Infrastructure (Docker)

We use the official `pgvector` image to avoid manual compilation issues.

```bash
# Start the PostgreSQL 17 container with pgvector support
docker run -d \
  --name LilyDB_server \
  -e POSTGRES_PASSWORD='your_password' \
  -e POSTGRES_DB=LilyDB \
  -p 5432:5432 \
  pgvector/pgvector:pg17

```

### 3. Initialize Schema

Connect to your database

``` shell
docker exec -it LilyDB_server psql -U postgres

\c LilyDB
```

Run the following to create the necessary database and enable vector support:

```sql
CREATE TABLE IF NOT EXISTS inventory (
    id SERIAL PRIMARY KEY,
    item_name VARCHAR(100) NOT NULL UNIQUE,
    category VARCHAR(50),
    quantity DECIMAL(10, 2) DEFAULT 0,
    unit VARCHAR(20),
    min_threshold DECIMAL(10, 2) DEFAULT 1,
    expiry_date DATE,
    storage_location VARCHAR(50),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    embedding VECTOR(768) 
);

CREATE EXTENSION IF NOT EXISTS vector;
-- Then execute the contents of src/server/schema.sql

CREATE INDEX ON inventory USING hnsw (embedding vector_cosine_ops);
```

### 4. Application Setup

```bash
# Clone and sync dependencies
git clone https://github.com/Weizitong/Assistant_Lily.git
cd home-mcp-server
uv sync

# Set Environment Variables
export GOOGLE_API_KEY='your_actual_api_key_here'

```

---

## 🏃 Usage

Run the Gemini Host script. It will spin up the local MCP server and establish a secure link.

```bash
uv run inventory-server

```

### Example Commands:

* **"我买了3瓶牛奶"**: AI maps "牛奶" to the stored **"Milk"** vector and updates quantity.
* **"还有青椒吗？"**: AI performs a similarity search to find **"Green Pepper"**.
* **"What items are low on stock?"**: Queries the database using `min_threshold`.

---

## 🏗️ Technical Retrospective

### Semantic Mapping Layer

Instead of fragile string matching, we use **Cosine Similarity** via `pgvector`. Every item name is converted into a **768-dimensional vector** using `text-embedding-004`. This allows for high-precision, cross-lingual entity resolution.

### HNSW Indexing

To ensure $O(\log n)$ search performance, we utilize **HNSW (Hierarchical Navigable Small World)** indices. This ensures the system remains fast even as your inventory grows.

### Async Handshake Logic

We utilize a manual `while` loop to process `function_call` parts. This ensures maximum stability and clear visibility into when Gemini is "thinking" vs. when the local "tool" is executing.

---

## 🤝 Contributors

* **@weizitong**
* **@partner-name**
---