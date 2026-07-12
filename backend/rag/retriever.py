from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaEmbeddings


# Create embeddings using Ollama
embeddings = OllamaEmbeddings(
    model="nomic-embed-text"
)


# Load the FAISS vector store
vector_store = FAISS.load_local(
    "backend/vectorstore",
    embeddings,
    allow_dangerous_deserialization=True
)


# Create a retriever (returns top 3 relevant chunks)
retriever = vector_store.as_retriever(
    search_kwargs={"k": 3}
)


def retrieve_contract_clauses(query: str):
    documents = retriever.invoke(query)
    return documents