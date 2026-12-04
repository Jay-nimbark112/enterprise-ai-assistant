"use client";

import { useEffect, useState } from "react";
import { checkBackendHealth } from "@/src/lib/api";

export default function BackendStatus() {
    const [status, setStatus] = useState("Checking...");
    const [connected, setConnected] = useState(false);

    useEffect(() => {
        async function checkConnection() {
            try {
                const response = await checkBackendHealth();

                setStatus(response.status);
                setConnected(true);
            } catch {
                setStatus("Disconnected");
                setConnected(false);
            }
        }

        checkConnection();
    }, []);

    return (
        <div className="flex items-center gap-2">
            <span
                className={`h-2.5 w-2.5 rounded-full ${connected ? "bg-green-500" : "bg-red-500"
                    }`}
            />

            <span className="text-sm text-slate-600">
                Backend: {status}
            </span>
        </div>
    );
}