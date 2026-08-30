"use client";

import { useState } from "react";
import Link from "next/link";
import { getIncidents } from "@/lib/api";
import { useFetch } from "@/lib/useFetch";
import { formatDateTime } from "@/lib/format";
import Panel from "@/components/Panel";
import SeverityBadge from "@/components/SeverityBadge";
import StatusBadge from "@/components/StatusBadge";
import Pagination from "@/components/Pagination";
import { FilterBar, FilterSelect } from "@/components/FilterBar";
import { LoadingBlock, ErrorBlock, EmptyBlock } from "@/components/DataState";

const SEVERITIES = ["INFORMATIONAL", "LOW", "MEDIUM", "HIGH", "CRITICAL"];
const STATUSES = ["OPEN", "INVESTIGATING", "CONTAINED", "RESOLVED", "FALSE_POSITIVE"];
const PAGE_SIZE = 25;

export default function IncidentsPage() {
  const [page, setPage] = useState(1);
  const [severity, setSeverity] = useState("");
  const [status, setStatus] = useState("");

  const { data, loading, error } = useFetch(
    () => getIncidents({ page, page_size: PAGE_SIZE, severity: severity || undefined, status: status || undefined }),
    [page, severity, status]
  );

  function resetToFirstPage(setter: (v: string) => void) {
    return (value: string) => {
      setter(value);
      setPage(1);
    };
  }

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-lg font-semibold text-foreground">Incidents</h1>
        <p className="text-sm text-muted">Correlated cases an analyst investigates -- not just raw alerts.</p>
      </div>

      <Panel>
        <FilterBar>
          <FilterSelect value={severity} onChange={resetToFirstPage(setSeverity)} options={SEVERITIES} placeholder="Severity" />
          <FilterSelect value={status} onChange={resetToFirstPage(setStatus)} options={STATUSES} placeholder="Status" />
        </FilterBar>

        {loading && <LoadingBlock />}
        {error && <ErrorBlock message={error} />}
        {data && data.items.length === 0 && <EmptyBlock />}
        {data && data.items.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border text-left text-xs text-muted">
                  <th className="px-4 py-2 font-medium">ID</th>
                  <th className="px-4 py-2 font-medium">Title</th>
                  <th className="px-4 py-2 font-medium">Severity</th>
                  <th className="px-4 py-2 font-medium">Source IP</th>
                  <th className="px-4 py-2 font-medium">User</th>
                  <th className="px-4 py-2 font-medium">Risk</th>
                  <th className="px-4 py-2 font-medium">Status</th>
                  <th className="px-4 py-2 font-medium">Created</th>
                </tr>
              </thead>
              <tbody>
                {data.items.map((incident) => (
                  <tr key={incident.id} className="border-b border-border last:border-0 hover:bg-surface-2/50">
                    <td className="px-4 py-2 font-mono text-xs">
                      <Link href={`/incidents/${incident.id}`} className="text-accent hover:underline">
                        {incident.id}
                      </Link>
                    </td>
                    <td className="px-4 py-2">{incident.title}</td>
                    <td className="px-4 py-2">
                      <SeverityBadge severity={incident.severity} />
                    </td>
                    <td className="px-4 py-2 font-mono text-xs">{incident.source_ip || "-"}</td>
                    <td className="px-4 py-2 text-xs">{incident.username || "-"}</td>
                    <td className="px-4 py-2 text-xs tabular-nums">{incident.risk_score}</td>
                    <td className="px-4 py-2">
                      <StatusBadge status={incident.status} />
                    </td>
                    <td className="px-4 py-2 text-xs whitespace-nowrap text-muted">{formatDateTime(incident.created_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        {data && <Pagination page={page} pageSize={PAGE_SIZE} total={data.total} onChange={setPage} />}
      </Panel>
    </div>
  );
}
