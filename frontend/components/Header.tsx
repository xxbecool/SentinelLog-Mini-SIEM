"use client";

import { useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import { Search } from "lucide-react";

export default function Header() {
  const router = useRouter();
  const [query, setQuery] = useState("");

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (query.trim()) {
      router.push(`/search?q=${encodeURIComponent(query.trim())}`);
    }
  }

  return (
    <header className="flex h-14 shrink-0 items-center justify-between border-b border-border bg-surface px-4">
      <div className="flex items-center gap-3">
        <span className="text-sm font-semibold text-foreground">SentinelLog</span>
        <span className="hidden text-xs text-muted sm:inline">Security Log Analyzer &amp; Mini SIEM</span>
        <span className="inline-flex items-center gap-1.5 rounded-full border border-sev-medium/40 bg-sev-medium/10 px-2 py-0.5 text-[11px] font-medium text-sev-medium">
          <span className="h-1.5 w-1.5 rounded-full bg-sev-medium" />
          DEMO MODE
        </span>
      </div>
      <form onSubmit={handleSubmit} className="relative w-full max-w-xs">
        <Search size={14} className="pointer-events-none absolute top-1/2 left-2.5 -translate-y-1/2 text-muted" />
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          type="text"
          placeholder="Search IP, user, event, rule..."
          className="w-full rounded border border-border bg-surface-2 py-1.5 pr-2 pl-8 text-xs text-foreground placeholder:text-muted focus:border-accent focus:outline-none"
        />
      </form>
    </header>
  );
}
