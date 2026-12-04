"use client";

import { useEffect, useState } from "react";
import BackendStatus from "./components/BackendStatus";
import DocumentUpload from "./components/DocumentUpload";
import DocumentList from "./components/DocumentList";
import ChatInterface from "./components/ChatInterface";
import { getDocuments } from "@/src/lib/api";

export default function Home() {
  const [totalDocuments, setTotalDocuments] = useState(0);
  const [darkMode, setDarkMode] = useState(false);

  useEffect(() => {
    async function fetchDocumentCount() {
      try {
        const response = await getDocuments();
        setTotalDocuments(response.total_documents);
      } catch (error) {
        console.error("Failed to fetch document count:", error);
      }
    }

    fetchDocumentCount();

    window.addEventListener("documents-updated", fetchDocumentCount);

    return () => {
      window.removeEventListener(
        "documents-updated",
        fetchDocumentCount
      );
    };
  }, []);

  return (
    <div
      className={`min-h-screen ${darkMode ? "app-dark bg-slate-900" : "bg-slate-50"
        }`}
    >
      <div className="flex min-h-screen">
        {/* Sidebar */}
        <aside className="hidden w-64 flex-col border-r border-slate-200 bg-white p-6 md:flex">
          <h1 className="mb-10 text-2xl font-bold text-blue-600">
            EnterpriseAI
          </h1>

          <nav className="space-y-3">
            <a
              href="#dashboard"
              className="block rounded-lg bg-blue-50 px-4 py-3 font-medium text-blue-700"
            >
              Dashboard
            </a>

            <a
              href="#documents"
              className="block rounded-lg px-4 py-3 text-slate-600 hover:bg-slate-100"
            >
              Documents
            </a>

            <a
              href="#assistant"
              className="block rounded-lg px-4 py-3 text-slate-600 hover:bg-slate-100"
            >
              AI Assistant
            </a>

            <span className="block px-4 py-3 text-slate-400">
              Settings — Coming Soon
            </span>
          </nav>
        </aside>

        {/* Main Content */}
        <main id="dashboard" className="min-w-0 flex-1 p-5 md:p-8">
          {/* Header */}
          <header className="mb-8 flex flex-wrap items-center justify-between gap-4">
            <div>
              <h2 className="text-2xl font-bold text-slate-900">
                Dashboard
              </h2>

              <p className="mt-1 text-sm text-slate-500">
                Manage your documents and AI assistant.
              </p>
            </div>

            <div className="flex items-center gap-4">
              <BackendStatus />

              <button
                onClick={() => setDarkMode((previous) => !previous)}
                className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm text-slate-700"
              >
                {darkMode ? "Light Mode" : "Dark Mode"}
              </button>
            </div>
          </header>

          {/* Statistics */}
          <section className="mb-8 grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div className="rounded-xl border border-slate-200 bg-white p-6">
              <p className="text-sm text-slate-500">
                Total Documents
              </p>

              <p className="mt-2 text-3xl font-bold text-slate-900">
                {totalDocuments}
              </p>
            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-6">
              <p className="text-sm text-slate-500">
                AI Assistant
              </p>

              <p className="mt-2 text-lg font-semibold text-green-600">
                Ready to Answer
              </p>
            </div>
          </section>

          {/* Upload */}
          <section className="mb-8">
            <DocumentUpload />
          </section>

          {/* Documents */}
          <section id="documents" className="mb-8">
            <DocumentList />
          </section>

          {/* AI Assistant */}
          <section id="assistant">
            <ChatInterface />
          </section>
        </main>
      </div>
    </div>
  );
}