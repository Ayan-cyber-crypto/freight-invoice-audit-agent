from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS


def create_vector_store(pdf_path: str):
    # Load the PDF document
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()

    # Split the document into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = text_splitter.split_documents(documents)

    # Create embeddings using Ollama
    embeddings = OllamaEmbeddings(
        model="nomic-embed-text"
    )

    # Create FAISS vector store
    vector_store = FAISS.from_documents(
        documents=chunks,
        embedding=embeddings
    )

    # Save vector store
    vector_store.save_local("backend/vectorstore")


# Temporary test
if __name__ == "__main__":
    create_vector_store("uploads/contracts/contract.pdf")