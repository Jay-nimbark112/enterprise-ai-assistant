
from app.rag.vector_store import VectorStore

vector_store = VectorStore()

chunks = vector_store.get_all_chunks()

for chunk in chunks:

    if chunk["document_name"] == "company_policy.pdf":

        print("\nPage:", chunk["page_number"])
        print("Chunk ID:", chunk["chunk_id"])
        print("Content:", chunk["text"])

vector_store.close()
