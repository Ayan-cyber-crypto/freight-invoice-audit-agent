from backend.rag.retriever import retrieve_contract_clauses

documents = retrieve_contract_clauses(
    "What is the transportation rate per kg?"
)

for i, doc in enumerate(documents, start=1):
    print(f"\n---------- Chunk {i} ----------")
    print(doc.page_content)
    print("Page:", doc.metadata["page"] + 1)