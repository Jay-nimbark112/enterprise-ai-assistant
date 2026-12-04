"use client";

import { useState } from "react";
import { askQuestion, ChatResponse } from "@/src/lib/api";

interface Message {
    role: "user" | "assistant";
    content: string;
    sources?: ChatResponse["sources"];
}

export default function ChatInterface() {
    const [question, setQuestion] = useState("");
    const [messages, setMessages] = useState<Message[]>([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
        event.preventDefault();

        const currentQuestion = question.trim();

        if (!currentQuestion || loading) return;

        setMessages((previous) => [
            ...previous,
            { role: "user", content: currentQuestion },
        ]);

        setQuestion("");
        setLoading(true);
        setError("");

        try {
            const response = await askQuestion(currentQuestion);

            setMessages((previous) => [
                ...previous,
                {
                    role: "assistant",
                    content: response.answer,
                    sources: response.sources,
                },
            ]);
        } catch (err) {
            setError(
                err instanceof Error ? err.message : "Failed to get an answer."
            );
        } finally {
            setLoading(false);
        }
    }

    return (
        <div className="rounded-xl border border-slate-200 bg-white p-6">
            <h2 className="mb-4 text-lg font-semibold text-slate-900">
                AI Assistant
            </h2>

            <div className="mb-5 max-h-[450px] min-h-[200px] space-y-4 overflow-y-auto rounded-lg bg-slate-50 p-4">
                {messages.length === 0 && (
                    <p className="text-sm text-slate-500">
                        Ask a question about your uploaded documents.
                    </p>
                )}

                {messages.map((message, index) => (
                    <div
                        key={index}
                        className={`rounded-lg p-3 ${message.role === "user"
                                ? "ml-auto max-w-[85%] bg-blue-600 text-white"
                                : "mr-auto max-w-[95%] border border-slate-200 bg-white text-slate-800"
                            }`}
                    >
                        <p className="mb-1 text-xs font-semibold uppercase opacity-70">
                            {message.role === "user" ? "You" : "AI Assistant"}
                        </p>

                        <p className="whitespace-pre-wrap text-sm">
                            {message.content}
                        </p>

                        {message.sources && message.sources.length > 0 && (
                            <div className="mt-3 border-t border-slate-200 pt-2">
                                <p className="mb-1 text-xs font-semibold">
                                    Sources
                                </p>

                                {message.sources.map((source, sourceIndex) => (
                                    <p key={sourceIndex} className="text-xs opacity-80">
                                        {source.document} — Page {source.page}
                                    </p>
                                ))}
                            </div>
                        )}
                    </div>
                ))}

                {loading && (
                    <p className="text-sm text-slate-500">
                        AI is thinking...
                    </p>
                )}
            </div>

            {error && (
                <p className="mb-3 text-sm text-red-600">{error}</p>
            )}

            <form onSubmit={handleSubmit} className="flex gap-2">
                <input
                    type="text"
                    value={question}
                    onChange={(event) => setQuestion(event.target.value)}
                    placeholder="Ask something about your documents..."
                    disabled={loading}
                    className="min-w-0 flex-1 rounded-lg border border-slate-300 px-4 py-3 text-sm text-slate-900 outline-none focus:border-blue-500"
                />

                <button
                    type="submit"
                    disabled={!question.trim() || loading}
                    className="rounded-lg bg-blue-600 px-5 py-3 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
                >
                    Send
                </button>
            </form>
        </div>
    );
}