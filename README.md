# AI All Together

An Engineering AI Agent that combines **RAG** (Retrieval-Augmented Generation) with **MCP** (Model Context Protocol) tools. It answers engineering questions by searching internal documentation and calling live tools for project and ticket information.

## Features

- **RAG knowledge base** — Stores and retrieves engineering docs using ChromaDB and OpenAI embeddings
- **MCP tools** — Exposes tools like project owner lookup and ticket status via a FastMCP server
- **Agent loop** — Uses GPT-4.1 to decide when to search docs vs. call MCP tools

## Prerequisites

- Python 3.10 or later
- An [OpenAI API key](https://platform.openai.com/api-keys)

## Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd ai-all-together
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate   # macOS / Linux
# .venv\Scripts\activate    # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set environment variables

Export your OpenAI API key before running the agent:

```bash
export OPENAI_API_KEY="your-api-key-here"
```

Alternatively, create a `.env` file in the project root (this file is gitignored):

```bash
OPENAI_API_KEY=your-api-key-here
```

If you use a `.env` file, load it into your shell before running:

```bash
export $(grep -v '^#' .env | xargs)
```

## Usage

Run the agent from the project root:

```bash
python main.py
```

You will be prompted to enter a question. The agent will:

1. Connect to the local MCP server (`mcp_server.py`)
2. Discover available tools
3. Search the RAG knowledge base or call MCP tools as needed
4. Return a final answer

### Example questions

- "How long do access tokens last?"
- "Who owns the authentication project?"
- "What is the status of ticket AUTH-123?"

## Project structure

```
ai-all-together/
├── main.py          # Entry point — RAG + MCP agent loop
├── mcp_server.py    # FastMCP server with engineering tools
├── agent.py         # Standalone agent example (earlier iteration)
├── rag-layer.py     # Standalone RAG layer example
├── requirements.txt
├── docs/
│   ├── architecture.md
│   ├── authentication.md
│   └── deployment.md
└── chroma/          # ChromaDB vector store (created at runtime)
```

## How it works

```
User question
     │
     ▼
┌─────────────┐     ┌──────────────────┐
│  GPT-4.1    │────▶│  RAG (ChromaDB)  │  Search internal docs
│  Agent      │     └──────────────────┘
│             │     ┌──────────────────┐
│             │────▶│  MCP Tools       │  Project owner, ticket status
└─────────────┘     └──────────────────┘
     │
     ▼
Final answer
```

## Documentation

Additional docs live in the [`docs/`](docs/) directory:

- [Architecture](docs/architecture.md)
- [Authentication](docs/authentication.md)
- [Deployment](docs/deployment.md)

## License

See the repository for license details.
