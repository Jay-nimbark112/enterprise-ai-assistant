from app.rag.vector_store import VectorStore
from app.rag.embedding_service import EmbeddingService
from app.rag.hybrid_search import HybridSearch
from app.rag.answerability import AnswerabilityChecker

vector_store = VectorStore()
embedding_service = EmbeddingService()

try:
    chunks = vector_store.get_all_chunks()

    print("Total stored chunks:", len(chunks))

    hybrid_search = HybridSearch(
        vector_store=vector_store,
        chunks=chunks
    )

    print("Unique chunks in BM25:", len(hybrid_search.chunks))

    # Retrieve using annual leave question
    question = "How many paid annual leave days do employees get?"

    query_embedding = embedding_service.generate_embedding(
        question
    )

    results = hybrid_search.search(
        query=question,
        query_embedding=query_embedding,
        limit=5
    )

    print("\nSearch Results:")

    for index, result in enumerate(results, start=1):

        payload = result["payload"]

        print(f"\nRank: {index}")
        print("Page:", payload["page_number"])
        print("Vector Score:", result["vector_score"])
        print("Text:", payload["text"][:200])

    checker = AnswerabilityChecker()

    is_answerable = checker.check(
        question=question,
        search_results=results
    )

    print("Annual leave question answerable:", is_answerable)

    
finally:
    vector_store.close()