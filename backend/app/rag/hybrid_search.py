
import re
from rank_bm25 import BM25Okapi
from sympy import limit


class HybridSearch:

    def __init__(self, vector_store, chunks):

        self.vector_store = vector_store

        # Remove duplicate logical chunks
        unique_chunks = {}

        for chunk in chunks:
            key = self._get_key(chunk)
            unique_chunks[key] = chunk

        self.chunks = list(unique_chunks.values())

        # Prepare BM25 keyword-search index
        self.tokenized_corpus = [
            self._tokenize(chunk["text"])
            for chunk in self.chunks
        ]

        self.bm25 = (
            BM25Okapi(self.tokenized_corpus)
            if self.tokenized_corpus
            else None
        )

    def _tokenize(self, text):

        return re.findall(
            r"\b\w+\b",
            text.lower()
        )

    def _get_key(self, payload):

        return (
            payload["document_name"],
            payload["page_number"],
            payload["chunk_id"]
        )

    def search(
        self,
        query,
        query_embedding,
        limit=5,
        candidate_limit=10
    ):

        # 1. Vector search
        vector_results = self.vector_store.search(
            query_embedding,
            limit=candidate_limit
        )

        # 2. BM25 keyword search
        query_tokens = self._tokenize(query)

        bm25_results = []

        if self.bm25 and query_tokens:

            scores = self.bm25.get_scores(query_tokens)

            ranked_indexes = sorted(
                range(len(scores)),
                key=lambda index: scores[index],
                reverse=True
            )

            for index in ranked_indexes[:candidate_limit]:

                chunk = self.chunks[index]

                bm25_results.append({
                    "payload": chunk,
                    "bm25_score": float(scores[index])
                })

        # 3. Reciprocal Rank Fusion
        rrf_k = 60
        fused_results = {}

        for rank, result in enumerate(
            vector_results,
            start=1
        ):

            payload = result.payload
            key = self._get_key(payload)

            if key not in fused_results:

                fused_results[key] = {
                    "payload": payload,
                    "rrf_score": 0,
                    "vector_score": result.score,
                    "bm25_score": None
                }

            fused_results[key]["rrf_score"] += (
                1 / (rrf_k + rank)
            )

        for rank, result in enumerate(
            bm25_results,
            start=1
        ):

            payload = result["payload"]
            key = self._get_key(payload)

            if key not in fused_results:

                fused_results[key] = {
                    "payload": payload,
                    "rrf_score": 0,
                    "vector_score": None,
                    "bm25_score": result["bm25_score"]
                }

            else:

                fused_results[key]["bm25_score"] = (
                    result["bm25_score"]
                )

            fused_results[key]["rrf_score"] += (
                1 / (rrf_k + rank)
            )

        # 4. Sort by fused relevance score
        final_results = sorted(
            fused_results.values(),
            key=lambda item: item["rrf_score"],
            reverse=True
        )

        similarity_threshold = 0.50

        filtered_results = [
            result
            for result in final_results
            if (
                result["vector_score"] is not None
                and result["vector_score"] >= similarity_threshold
            )
        ]

        return filtered_results[:limit]