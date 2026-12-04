
from app.rag.document_loader import extract_pdf
from app.rag.chunker import create_chunks
from app.rag.embedding_service import EmbeddingService
from app.rag.vector_store import VectorStore
from app.rag.hybrid_search import HybridSearch
from app.rag.context_builder import ContextBuilder
from app.services.mock_llm import MockLLM 


vector_store = None

try:
    # 1. Extract PDF text
    pages = extract_pdf("sample_documents/company_policy.pdf")

    print("Extracted pages:", len(pages))

    # 2. Create chunks
    chunks = create_chunks(pages)

    print("Created chunks:", len(chunks))

    # 3. Initialize embedding service
    embedding_service = EmbeddingService()

    # 4. Generate embeddings
    texts = [chunk["text"] for chunk in chunks]

    embeddings = embedding_service.generate_embeddings(texts)

    print("Generated embeddings:", len(embeddings))

    # 5. Initialize vector store
    vector_store = VectorStore()
    

    # 6. Store chunks in Qdrant
    stored_count = vector_store.store_chunks(
        chunks,
        embeddings,
        "company_policy.pdf"
    )

    print("\nStored chunks:", stored_count)

    # 7. Check total points in Qdrant
    count_result = vector_store.client.count(
        collection_name=vector_store.collection_name,
        exact=True
    )

    print("Total points in Qdrant:", count_result.count)

    # 8. Initialize hybrid search
    hybrid_search = HybridSearch(
        vector_store=vector_store,
        chunks=chunks,
        document_name="company_policy.pdf"
    )

    # 9. Ask a question
    question = "How many annual paid leaves do employees get?"

    query_embedding = embedding_service.generate_embedding(question)

    # 10. Retrieve relevant chunks
    results = hybrid_search.search(
        query=question,
        query_embedding=query_embedding,
        limit=5
    )

    print("\n========== HYBRID SEARCH RESULTS ==========")

    for rank, result in enumerate(results, start=1):

        print(f"\nRank: {rank}")
        print("RRF Score:", result["rrf_score"])
        print("Vector Score:", result["vector_score"])
        print("BM25 Score:", result["bm25_score"])
        print("Document:", result["payload"]["document_name"])
        print("Page:", result["payload"]["page_number"])
        print("Text:", result["payload"]["text"][:300])

    # 11. Build context
    context_builder = ContextBuilder()

    context = context_builder.build_context(results)

    print("\n========== GENERATED CONTEXT ==========")
    print(context)

    # 12. Build LLM prompt
    prompt = context_builder.build_prompt(
        question=question,
        context=context
    )

    print("\n========== LLM PROMPT ==========")
    print(prompt)

    llm = MockLLM()
    answer = llm.generate(prompt)

    print("\n========== LLM ANSWER ==========")
    print(answer)

finally:
    # 13. Close Qdrant client
    if vector_store is not None:
        vector_store.close()
