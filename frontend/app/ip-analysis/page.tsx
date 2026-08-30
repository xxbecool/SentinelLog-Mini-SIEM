"use client";

import { useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { Search } from "lucide-react";
import { getTopSourceIPs } from "@/lib/api";
import { useFetch } from "@/lib/useFetch";
import { formatNumber } from "@/lib/format";
import Panel from "@/components/Panel";
import { LoadingBlock, ErrorBlock, EmptyBlock } from "@/components/DataState";

export default function IPAnalysisIndexPage() {
  const router = useRouter();
  const [query, setQuery] = useState("");
  const { data: topIps, loading, error } = useFetch(() => getTopSourceIPs(50), []);

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (query.trim()) router.push(`/ip-analysis/${encodeURIComponent(query.trim())}`);
  }

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-lg font-semibold text-foreground">IP Analysis</h1>
        <p className="text-sm text-muted">Investigate a source IP&apos;s event volume, auth outcomes, and risk.</p>
      </div>

      <Panel>
        <form onSubmit={handleSubmit} className="flex gap-2 border-b border-border p-3">
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Jump to an IP, e.g. 198.51.100.7"
            className="flex-1 rounded border border-border bg-surface-2 px-3 py-1.5 text-sm text-foreground placeholder:text-muted focus:border-accent focus:outline-none"
          />
          <button type="submit" className="flex items-center gap-1.5 rounded bg-accent px-3 py-1.5 text-sm text-white hover:bg-accent/90">
            <Search size={14} /> Look up
          </button>
        </form>

        {loading && <LoadingBlock />}
        {error && <ErrorBlock message={error} />}
        {topIps && topIps.length === 0 && <EmptyBlock />}
        {topIps && topIps.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border text-left text-xs text-muted">
                  <th className="px-4 py-2 font-medium">IP Address</th>
                  <th className="px-4 py-2 font-medium">Event Count</th>
                  <th className="px-4 py-2 font-medium">Failed Logins</th>
                  <th className="px-4 py-2 font-medium">Alerts</th>
                  <th className="px-4 py-2 font-medium">Risk Score</th>
                </tr>
              </thead>
              <tbody>
                {topIps.map((row) => (
                  <tr key={row.source_ip} className="border-b border-border last:border-0 hover:bg-surface-2/50">
                    <td className="px-4 py-2 font-mono">
                      <Link href={`/ip-analysis/${row.source_ip}`} className="text-accent hover:underline">
                        {row.source_ip}
                      </Link>
                    </td>
                    <td className="px-4 py-2 tabular-nums">{formatNumber(row.event_count)}</td>
                    <td className="px-4 py-2 tabular-nums">{formatNumber(row.failed_logins)}</td>
                    <td className="px-4 py-2 tabular-nums">{formatNumber(row.alerts)}</td>
                    <td className="px-4 py-2 tabular-nums">{row.risk_score}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Panel>
    </div>
  );
}
