"use client";

import { useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import { Search, User } from "lucide-react";
import Panel from "@/components/Panel";

export default function UserAnalysisIndexPage() {
  const router = useRouter();
  const [query, setQuery] = useState("");

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (query.trim()) router.push(`/user-analysis/${encodeURIComponent(query.trim())}`);
  }

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-lg font-semibold text-foreground">User Analysis</h1>
        <p className="text-sm text-muted">Investigate one account&apos;s authentication history and alerts.</p>
      </div>

      <Panel>
        <form onSubmit={handleSubmit} className="flex flex-col items-center gap-3 p-10 text-center">
          <User size={28} className="text-muted" />
          <p className="text-sm text-muted">Enter a username to look up their activity, e.g. <span className="font-mono text-foreground">admin</span></p>
          <div className="flex w-full max-w-sm gap-2">
            <input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="username"
              className="flex-1 rounded border border-border bg-surface-2 px-3 py-1.5 text-sm text-foreground placeholder:text-muted focus:border-accent focus:outline-none"
            />
            <button type="submit" className="flex items-center gap-1.5 rounded bg-accent px-3 py-1.5 text-sm text-white hover:bg-accent/90">
              <Search size={14} /> Look up
            </button>
          </div>
        </form>
      </Panel>
    </div>
  );
}
