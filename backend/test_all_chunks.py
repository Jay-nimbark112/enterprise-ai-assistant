
from app.rag.vector_store import VectorStore

vector_store = VectorStore()

try:
    chunks = vector_store.get_all_chunks()

    print("Total chunks:", len(chunks))

    for chunk in chunks:
        print("\nDocument:", chunk["document_name"])
        print("Page:", chunk["page_number"])
        print("Text:", chunk["text"][:150])

finally:
    vector_store.close()
