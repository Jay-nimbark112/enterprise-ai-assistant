
import os
import shutil
import logging
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware 

from fastapi import (
    FastAPI,
    HTTPException,
    UploadFile,
    File,
)

from pydantic import (
    BaseModel,
    Field,
    field_validator,
)

from app.rag.embedding_service import EmbeddingService
from app.rag.vector_store import VectorStore

from app.services.ingestion_service import IngestionService
from app.services.chat_service import ChatService
from app.services.gemini_llm import GeminiLLM


logger = logging.getLogger(__name__)

# Initialize shared services when FastAPI starts
@asynccontextmanager
async def lifespan(app: FastAPI):

    app.state.embedding_service = EmbeddingService()

    app.state.vector_store = VectorStore()

    app.state.llm_provider = GeminiLLM()

    app.state.chat_service = ChatService(
        embedding_service=app.state.embedding_service,
        vector_store=app.state.vector_store,
        llm_provider=app.state.llm_provider
    )

    yield

    # Close Qdrant when FastAPI shuts down
    app.state.vector_store.close()


# Create FastAPI application
app = FastAPI(
    title="Enterprise AI Assistant",
    description="An AI assistant powered by RAG",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request validation model
class ChatRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=2000
    )

    @field_validator("question")
    @classmethod
    def validate_question(cls, value):

        value = value.strip()

        if not value:
            raise ValueError("Question cannot be empty")

        return value


# Root endpoint
@app.get("/")
def root():

    return {
        "message": "Enterprise AI Assistant API is running"
    }


# Health endpoint
@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }



# Get all indexed documents
@app.get("/documents")
def get_documents():

    try:

        documents = app.state.vector_store.get_all_documents()

        return {
            "documents": documents,
            "total_documents": len(documents)
        }

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve documents"
        )



# Delete an indexed document
@app.delete("/documents/{document_name}")
def delete_document(document_name: str):

    try:

        # Check whether document exists
        documents = app.state.vector_store.get_all_documents()

        document_exists = any(
            document["document"] == document_name
            for document in documents
        )

        if not document_exists:
            raise HTTPException(
                status_code=404,
                detail="Document not found"
            )

        # Delete indexed chunks from Qdrant
        app.state.vector_store.delete_document(
            document_name=document_name
        )

        # Delete uploaded PDF from storage
        file_path = os.path.join(
            "uploaded_documents",
            os.path.basename(document_name)
        )

        if os.path.exists(file_path):
            os.remove(file_path)

        return {
            "message": "Document deleted successfully",
            "document": document_name
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to delete document"
        )



# Document upload endpoint
@app.post("/documents/upload")
def upload_document(
    file: UploadFile = File(...)
):

    # 1. Validate file extension
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    # 2. Read uploaded file
    file_content = file.file.read()

    # 3. Check empty file
    if not file_content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    # 4. Check maximum file size (10 MB)
    MAX_FILE_SIZE = 10 * 1024 * 1024

    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size cannot exceed 10 MB"
        )

    # 5. Validate PDF signature
    if not file_content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

    # Reset file pointer
    file.file.seek(0)

    # 6. Create upload directory
    upload_dir = "uploaded_documents"

    os.makedirs(
        upload_dir,
        exist_ok=True
    )

    # 7. Generate safe file path
    file_name = os.path.basename(file.filename)

    file_path = os.path.join(
        upload_dir,
        file_name
    )

    try:

        # 8. Save uploaded file
        with open(file_path, "wb") as buffer:

            shutil.copyfileobj(
                file.file,
                buffer
            )

        # 9. Initialize ingestion service
        ingestion_service = IngestionService(
            embedding_service=app.state.embedding_service,
            vector_store=app.state.vector_store
        )

        # 10. Process and index PDF
        result = ingestion_service.ingest_document(
            file_path=file_path,
            document_name=file_name
        )

        return {
            "message": "Document uploaded and indexed successfully",
            **result
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail="Document processing failed"
        )

    finally:

        file.file.close()


# Chat endpoint
@app.post("/chat")
def chat(request: ChatRequest):

    try:

        result = app.state.chat_service.answer(
            request.question
        )

        return result

    except Exception as error:

        logger.exception("Chat generation failed")

        raise HTTPException(
            status_code=500,
            detail="Failed to generate answer"
        ) from error