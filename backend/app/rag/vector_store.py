
from uuid import uuid5, NAMESPACE_URL

from qdrant_client import QdrantClient, models


class VectorStore:

    def __init__(self):
        self.client = QdrantClient(path="./qdrant_data")
        self.collection_name = "company_documents"

        self.create_collection()

    def create_collection(self):
        collections = self.client.get_collections().collections

        exists = any(
            collection.name == self.collection_name
            for collection in collections
        )

        if not exists:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=384,
                    distance=models.Distance.COSINE
                )
            )

    def store_chunks(self, chunks, embeddings, document_name):

        if len(chunks) != len(embeddings):
            raise ValueError(
                "Number of chunks must match number of embeddings"
            )

        points = []

        for chunk, embedding in zip(chunks, embeddings):

            # Generate deterministic ID
            point_id = str(
                uuid5(
                    NAMESPACE_URL,
                    f"{document_name}:{chunk['page_number']}:{chunk['chunk_id']}"
                )
            )

            points.append(
                models.PointStruct(
                    id=point_id,
                    vector=embedding,
                    payload={
                        "chunk_id": chunk["chunk_id"],
                        "document_name": document_name,
                        "page_number": chunk["page_number"],
                        "text": chunk["text"]
                    }
                )
            )

        self.client.upsert(
            collection_name=self.collection_name,
            points=points
        )

        return len(points)

    def search(self, query_embedding, limit=3):

        results = self.client.query_points(
            collection_name=self.collection_name,
            query=query_embedding,
            limit=limit,
            with_payload=True
        )

        return results.points

    def close(self):
        self.client.close()



    def get_all_chunks(self):
        all_chunks = []
        offset = None

        while True:
            points, next_offset = self.client.scroll(
                collection_name=self.collection_name,
                limit=100,
                offset=offset,
                with_payload=True,
                with_vectors=False
            )

            for point in points:
                all_chunks.append(point.payload)

            if next_offset is None:
                break

            offset = next_offset

        return all_chunks



    def get_all_documents(self):

        chunks = self.get_all_chunks()

        documents = {}

        for chunk in chunks:

            document_name = chunk["document_name"]

            if document_name not in documents:

                documents[document_name] = {
                    "document": document_name,
                    "pages": set(),
                    "chunks": set()
                }

            documents[document_name]["pages"].add(
                chunk["page_number"]
            )

            documents[document_name]["chunks"].add(
                chunk["chunk_id"]
            )

        result = []

        for document in documents.values():

            result.append({
                "document": document["document"],
                "pages": len(document["pages"]),
                "chunks": len(document["chunks"])
            })

        return result



    def delete_document(self, document_name: str):

        result = self.client.delete(
            collection_name=self.collection_name,
            points_selector=models.FilterSelector(
                filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="document_name",
                            match=models.MatchValue(
                                value=document_name
                            )
                        )
                    ]
                )
            ),
            wait=True
        )

        return result
