
const API_BASE_URL =
    process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

async function apiRequest<T>(
    endpoint: string,
    options?: RequestInit
): Promise<T> {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, options);

    if (!response.ok) {
        const errorData = await response.json().catch(() => null);

        throw new Error(
            errorData?.detail || `API request failed: ${response.status}`
        );
    }

    return response.json() as Promise<T>;
}

// Backend health
export async function checkBackendHealth() {
    return apiRequest<{ status: string }>("/health");
}

// Document types
export interface Document {
    document: string;
    pages: number;
    chunks: number;
}

export interface DocumentsResponse {
    documents: Document[];
    total_documents: number;
}

// Get all uploaded documents
export async function getDocuments() {
    return apiRequest<DocumentsResponse>("/documents");
}

// Upload PDF
export async function uploadDocument(file: File) {
    const formData = new FormData();
    formData.append("file", file);

    return apiRequest<{ message: string }>("/documents/upload", {
        method: "POST",
        body: formData,
    });
}

// Delete document
export async function deleteDocument(documentName: string) {
    return apiRequest<{ message: string }>(
        `/documents/${encodeURIComponent(documentName)}`,
        { method: "DELETE" }
    );
}

// Chat types
export interface ChatSource {
    document: string;
    page: number;
}

export interface ChatResponse {
    question: string;
    answer: string;
    sources: ChatSource[];
    invalid_source_ids: string[];
}

// Ask AI assistant
export async function askQuestion(question: string) {
    return apiRequest<ChatResponse>("/chat", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({ question }),
    });
}
