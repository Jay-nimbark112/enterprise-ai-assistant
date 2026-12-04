
from app.rag.hybrid_search import HybridSearch
from app.rag.context_builder import ContextBuilder
from app.rag.answerability import AnswerabilityChecker
from app.rag.citation_validator import CitationValidator
from app.rag.grounding_checker import GroundingChecker


class ChatService:

    def __init__(
        self,
        embedding_service,
        vector_store,
        llm_provider
    ):
        self.embedding_service = embedding_service
        self.vector_store = vector_store
        self.llm_provider = llm_provider

        self.context_builder = ContextBuilder()
        self.answerability_checker = AnswerabilityChecker()
        self.citation_validator = CitationValidator()
        self.grounding_checker = GroundingChecker()

    def answer(self, question: str):

        # 1. Retrieve stored chunks
        chunks = self.vector_store.get_all_chunks()

        if not chunks:
            return {
                "question": question,
                "answer": "No documents have been indexed yet.",
                "sources": []
            }

        # 2. Initialize hybrid search
        hybrid_search = HybridSearch(
            vector_store=self.vector_store,
            chunks=chunks
        )

        # 3. Generate question embedding
        query_embedding = (
            self.embedding_service.generate_embedding(question)
        )

        # 4. Retrieve relevant chunks
        search_results = hybrid_search.search(
            query=question,
            query_embedding=query_embedding,
            limit=5
        )

        if not search_results:
            return {
                "question": question,
                "answer": "I could not find the answer in the provided documents.",
                "sources": []
            }

        # 5. Check answerability
        is_answerable = self.answerability_checker.check(
            question=question,
            search_results=search_results
        )

        if not is_answerable:
            return {
                "question": question,
                "answer": "I could not find the answer in the provided documents.",
                "sources": []
            }

        # 6. Build context
        context = self.context_builder.build_context(
            search_results
        )

        # 7. Build prompt
        prompt = self.context_builder.build_prompt(
            question=question,
            context=context
        )

        # 8. Generate answer
        answer = self.llm_provider.generate(prompt)

        # 9. Handle fallback
        if answer.startswith("I could not find the answer"):
            return {
                "question": question,
                "answer": answer,
                "sources": []
            }

        # 10. Validate citations
        citation_result = self.citation_validator.validate(
            answer=answer,
            search_results=search_results
        )

        sources = citation_result["sources"]

        # 11. Check answer grounding
        is_grounded = self.grounding_checker.check(
            answer=answer,
            search_results=search_results,
            sources=sources
        )

        if not is_grounded:
            return {
                "question": question,
                "answer": "I could not verify the answer against the cited documents.",
                "sources": [],
                "invalid_source_ids": citation_result["invalid_source_ids"]
            }

        # 12. Return validated response
        return {
            "question": question,
            "answer": answer,
            "sources": sources,
            "invalid_source_ids": citation_result["invalid_source_ids"]
        }
