"use client";

import { useState } from "react";
import { uploadDocument } from "@/src/lib/api";

export default function DocumentUpload() {
    const [file, setFile] = useState<File | null>(null);
    const [loading, setLoading] = useState(false);
    const [message, setMessage] = useState("");
    const [error, setError] = useState("");

    async function handleUpload() {
        if (!file) {
            setError("Please select a PDF file.");
            return;
        }

        if (!file.name.toLowerCase().endsWith(".pdf")) {
            setError("Only PDF files are allowed.");
            return;
        }

        setLoading(true);
        setMessage("");
        setError("");

        try {
            const response = await uploadDocument(file);

            setMessage(response.message);
            setFile(null);

            window.dispatchEvent(new Event("documents-updated"));
        } catch (err) {
            setError(
                err instanceof Error ? err.message : "Upload failed."
            );
        } finally {
            setLoading(false);
        }
    }

    return (
        <div className="rounded-xl border border-slate-200 bg-white p-6">
            <h2 className="mb-2 text-lg font-semibold text-slate-900">
                Upload Document
            </h2>

            <p className="mb-4 text-sm text-slate-500">
                Select a PDF document to add it to your AI knowledge base.
            </p>

            <input
                type="file"
                accept=".pdf,application/pdf"
                onChange={(event) => {
                    setFile(event.target.files?.[0] || null);
                    setMessage("");
                    setError("");
                }}
                className="mb-4 block w-full text-sm text-slate-600"
            />

            <button
                onClick={handleUpload}
                disabled={!file || loading}
                className="rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
            >
                {loading ? "Uploading..." : "Upload PDF"}
            </button>

            {message && (
                <p className="mt-3 text-sm text-green-600">
                    {message}
                </p>
            )}

            {error && (
                <p className="mt-3 text-sm text-red-600">
                    {error}
                </p>
            )}
        </div>
    );
}