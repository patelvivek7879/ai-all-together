import os
import json
import chromadb
import sys

from openai import OpenAI

#MCP imports
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# ===================
# CONFIG
# ===================

client = OpenAI(
    api_key=os.environ['OPENAI_API_KEY']
)

LLM_MODEL = "gpt-4.1"
EMBEDDING_MODEL = "text-embedding-3-small"


# ===================
# RAG
# ===================

chroma = chromadb.PersistentClient(
    path = "./chroma"
)

collection = chroma.get_or_create_collection(
    name = "engineering_docs"
)

def embed(text: str):
    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=text
    )

    return response.data[0].embedding

def load_knowledge_base():
    """
    In a real application this would process PDFs,
    Markdown files, Confluence pages, GitHub docs, etc.
    """

    document = """
    # Engineering Documentation

    Our API uses JWT authentication.

    Access tokens expire after 15 minutes.

    Refresh tokens expire after 7 days.

    The authentication service is owned by the
    Platform Engineering team.
    """

    # Avoid inserting the same document every time
    existing = collection.get()

    if "engineering-doc" not in existing["ids"]:

        collection.add(
            ids=["engineering-doc"],
            documents=[document],
            embeddings=[embed(document)],
            metadatas=[
                {
                    "source": "engineering.md"
                }
            ]
        )


def search_rag(query: str):
    """
    Retrieve relevant information from the
    vector database.
    """

    query_embedding = embed(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=3
    )

    documents = results.get("documents", [[]])[0]

    return documents


# ============================================================
# MCP
# ============================================================

async def run_agent(user_question: str):

    # server_params = StdioServerParameters(
    #     command="python",
    #     args=["mcp_server.py"],
    #     env=os.environ.copy(),
    # )

    server_params = StdioServerParameters(
    command=sys.executable,
    args=["mcp_server.py"],
    env=os.environ.copy(),
)

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as mcp_session:

            # ------------------------------------------------
            # Connect to MCP server
            # ------------------------------------------------

            await mcp_session.initialize()

            # ------------------------------------------------
            # Discover MCP tools
            # ------------------------------------------------

            mcp_tools_result = await mcp_session.list_tools()

            mcp_tools = mcp_tools_result.tools

            # Convert MCP tools into OpenAI tool format
            openai_tools = []

            for tool in mcp_tools:

                openai_tools.append(
                    {
                        "type": "function",
                        "function": {
                            "name": tool.name,
                            "description": tool.description or "",
                            "parameters": tool.inputSchema,
                        },
                    }
                )

            # ------------------------------------------------
            # Add RAG as an Agent tool
            # ------------------------------------------------

            openai_tools.append(
                {
                    "type": "function",
                    "function": {
                        "name": "search_knowledge_base",
                        "description": (
                            "Search internal engineering "
                            "documentation."
                        ),
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "query": {
                                    "type": "string",
                                    "description": (
                                        "Question to search "
                                        "the documentation for"
                                    ),
                                }
                            },
                            "required": ["query"],
                        },
                    },
                }
            )

            # ------------------------------------------------
            # Agent messages
            # ------------------------------------------------

            messages = [
                {
                    "role": "system",
                    "content": """
You are an Engineering AI Agent.

You have access to:

1. A RAG knowledge base containing internal
   engineering documentation.

2. MCP tools that can access engineering systems.

Decide which tools are required to answer
the user's question.

Use RAG when the answer is in internal
documentation.

Use MCP tools when you need live/project
information.

You can use multiple tools for one question.

Never invent information.

After collecting the required information,
give a concise final answer.
""",
                },
                {
                    "role": "user",
                    "content": user_question,
                },
            ]

            # =================================================
            # AGENT LOOP
            # =================================================

            while True:

                response = client.chat.completions.create(
                    model=LLM_MODEL,
                    messages=messages,
                    tools=openai_tools,
                    tool_choice="auto",
                )

                assistant_message = response.choices[0].message

                # ------------------------------------------------
                # No tool required
                # ------------------------------------------------

                if not assistant_message.tool_calls:

                    return assistant_message.content

                # ------------------------------------------------
                # Add LLM message to conversation
                # ------------------------------------------------

                messages.append(
                    {
                        "role": "assistant",
                        "content": assistant_message.content,
                        "tool_calls": [
                            {
                                "id": call.id,
                                "type": "function",
                                "function": {
                                    "name": call.function.name,
                                    "arguments": call.function.arguments,
                                },
                            }
                            for call in assistant_message.tool_calls
                        ],
                    }
                )

                # ------------------------------------------------
                # Execute requested tools
                # ------------------------------------------------

                for call in assistant_message.tool_calls:

                    tool_name = call.function.name

                    arguments = json.loads(
                        call.function.arguments
                    )

                    # =============================================
                    # RAG TOOL
                    # =============================================

                    if tool_name == "search_knowledge_base":

                        result = search_rag(
                            arguments["query"]
                        )

                        tool_result = json.dumps(
                            {
                                "source": "RAG",
                                "documents": result,
                            }
                        )

                    # =============================================
                    # MCP TOOL
                    # =============================================

                    else:

                        mcp_result = await mcp_session.call_tool(
                            tool_name,
                            arguments,
                        )

                        tool_result = str(
                            mcp_result.content
                        )

                    # ------------------------------------------------
                    # Give tool result back to LLM
                    # ------------------------------------------------

                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": call.id,
                            "content": tool_result,
                        }
                    )

documents = [
    {
        "id": "auth",
        "text": """
        Our API uses JWT authentication.
        Access tokens expire after 15 minutes.
        Refresh tokens expire after 7 days.
        """
    },
    {
        "id": "deployment",
        "text": """
        Production deployments are performed using Docker.
        The application runs on Kubernetes.
        """
    }
]


for doc in documents:
    collection.add(
        ids=[doc["id"]],
        documents=[doc["text"]],
        embeddings=[embed(doc["text"])]
    )
# RAG retrieval function

def search_docs(query: str, k: int = 3):

    query_embedding = embed(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=k
    )

    return results["documents"][0]


# ============================================================
# APPLICATION ENTRY POINT
# ============================================================

async def main():

    # Build RAG knowledge base
    load_knowledge_base()

    print("\nEngineering AI Agent")
    print("--------------------")
    print("Type 'quit' or 'exit' to stop.\n")

    while True:
        question = input("Ask a question: ").strip()

        if not question:
            continue

        if question.lower() in {"quit", "exit"}:
            print("Goodbye!")
            break

        answer = await run_agent(question)

        print("\nAgent:")
        print(answer)
        print()


if __name__ == "__main__":

    import asyncio

    asyncio.run(main())