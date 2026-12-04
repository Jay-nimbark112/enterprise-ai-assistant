
from app.rag.document_loader import extract_pdf
from app.rag.chunker import create_chunks


class IngestionService:

    def __init__(self, embedding_service, vector_store):

        self.embedding_service = embedding_service
        self.vector_store = vector_store

    def ingest_document(self, file_path: str, document_name: str):

        # 1. Extract PDF pages
        pages = extract_pdf(file_path)

        if not pages:
            raise ValueError("No readable text found in PDF")

        # 2. Create chunks
        chunks = create_chunks(pages)

        if not chunks:
            raise ValueError("No chunks created from PDF")

        # 3. Generate embeddings for new chunks
        texts = [
            chunk["text"]
            for chunk in chunks
        ]

        embeddings = self.embedding_service.generate_embeddings(
            texts
        )

        # 4. Remove previous indexed version
        self.vector_store.delete_document(
            document_name=document_name
        )

        # 5. Store the new version
        stored_count = self.vector_store.store_chunks(
            chunks=chunks,
            embeddings=embeddings,
            document_name=document_name
        )

        return {
            "document": document_name,
            "pages_processed": len(pages),
            "chunks_created": len(chunks),
            "chunks_stored": stored_count
        }
