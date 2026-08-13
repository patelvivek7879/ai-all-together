from openai import OpenAI
import chromadb

client = OpenAI()

chroma = chromadb.PersistentClient(
    path = "./chroma"
)

collection = chroma.get_or_create_collection(
    name = "engineering_docs"
)

def embed(text: str):
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )

    return response.data[0].embedding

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
        emdeddings=[embed(doc["text"])]
    )
# RAG retrieval function

def search_docs(query: str, k: int = 3):

    query_embedding = embed(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=k
    )

    return results["documents"][0]


# docs = search_docs(
#     "How long does an access tokenb last?"
# )

# print(docs)