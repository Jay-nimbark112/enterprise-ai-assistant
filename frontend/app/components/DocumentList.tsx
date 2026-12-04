"use client";

import { useCallback, useEffect, useState } from "react";
import { deleteDocument, getDocuments, Document } from "@/src/lib/api";

export default function DocumentList() {
    const [documents, setDocuments] = useState<Document[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [deleting, setDeleting] = useState<string | null>(null);

    const fetchDocuments = useCallback(async () => {
        try {
            setError("");
            const response = await getDocuments();
            setDocuments(response.documents);
        } catch (err) {
            setError(
                err instanceof Error ? err.message : "Failed to load documents."
            );
        } finally {
            setLoading(false);
        }
    }, []);

    useEffect(() => {
        fetchDocuments();

        window.addEventListener("documents-updated", fetchDocuments);

        return () => {
            window.removeEventListener("documents-updated", fetchDocuments);
        };
    }, [fetchDocuments]);

    async function handleDelete(documentName: string) {
        const confirmed = window.confirm(
            `Are you sure you want to delete ${documentName}?`
        );

        if (!confirmed) return;

        try {
            setDeleting(documentName);
            setError("");

            await deleteDocument(documentName);

            window.dispatchEvent(new Event("documents-updated"));
            await fetchDocuments();
        } catch (err) {
            setError(
                err instanceof Error ? err.message : "Failed to delete document."
            );
        } finally {
            setDeleting(null);
        }
    }

    if (loading) {
        return <p className="text-sm text-slate-500">Loading documents...</p>;
    }

    return (
        <div className="rounded-xl border border-slate-200 bg-white p-6">
            <div className="mb-4 flex items-center justify-between">
                <h2 className="text-lg font-semibold text-slate-900">
                    Uploaded Documents
                </h2>

                <button
                    onClick={fetchDocuments}
                    className="rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-700 hover:bg-slate-50"
                >
                    Refresh
                </button>
            </div>

            {error && (
                <p className="mb-4 text-sm text-red-600">{error}</p>
            )}

            {documents.length === 0 ? (
                <p className="text-sm text-slate-500">
                    No documents uploaded yet.
                </p>
            ) : (
                <div className="space-y-3">
                    {documents.map((document) => (
                        <div
                            key={document.document}
                            className="flex flex-col justify-between gap-3 rounded-lg border border-slate-200 p-4 sm:flex-row sm:items-center"
                        >
                            <div>
                                <p className="font-medium text-slate-800">
                                    {document.document}
                                </p>

                                <p className="mt-1 text-sm text-slate-500">
                                    {document.pages} pages · {document.chunks} chunks
                                </p>
                            </div>

                            <button
                                onClick={() => handleDelete(document.document)}
                                disabled={deleting === document.document}
                                className="rounded-lg bg-red-50 px-4 py-2 text-sm font-medium text-red-600 hover:bg-red-100 disabled:opacity-50"
                            >
                                {deleting === document.document
                                    ? "Deleting..."
                                    : "Delete"}
                            </button>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}