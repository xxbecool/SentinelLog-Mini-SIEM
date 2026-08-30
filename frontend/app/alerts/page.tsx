"use client";

import { useState } from "react";
import Link from "next/link";
import { getAlerts } from "@/lib/api";
import { useFetch } from "@/lib/useFetch";
import { formatDateTime } from "@/lib/format";
import Panel from "@/components/Panel";
import SeverityBadge from "@/components/SeverityBadge";
import StatusBadge from "@/components/StatusBadge";
import Pagination from "@/components/Pagination";
import { FilterBar, FilterInput, FilterSelect } from "@/components/FilterBar";
import { LoadingBlock, ErrorBlock, EmptyBlock } from "@/components/DataState";

const SEVERITIES = ["INFORMATIONAL", "LOW", "MEDIUM", "HIGH", "CRITICAL"];
const STATUSES = ["OPEN", "ACKNOWLEDGED", "CLOSED"];
const PAGE_SIZE = 25;

export default function AlertsPage() {
  const [page, setPage] = useState(1);
  const [severity, setSeverity] = useState("");
  const [status, setStatus] = useState("");
  const [sourceIp, setSourceIp] = useState("");

  const { data, loading, error } = useFetch(
    () => getAlerts({ page, page_size: PAGE_SIZE, severity: severity || undefined, status: status || undefined, source_ip: sourceIp || undefined }),
    [page, severity, status, sourceIp]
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
        <h1 className="text-lg font-semibold text-foreground">Alerts</h1>
        <p className="text-sm text-muted">Output of the detection engine -- one row per rule match.</p>
      </div>

      <Panel>
        <FilterBar>
          <FilterSelect value={severity} onChange={resetToFirstPage(setSeverity)} options={SEVERITIES} placeholder="Severity" />
          <FilterSelect value={status} onChange={resetToFirstPage(setStatus)} options={STATUSES} placeholder="Status" />
          <FilterInput value={sourceIp} onChange={resetToFirstPage(setSourceIp)} placeholder="Source IP" />
        </FilterBar>

        {loading && <LoadingBlock />}
        {error && <ErrorBlock message={error} />}
        {data && data.items.length === 0 && <EmptyBlock />}
        {data && data.items.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border text-left text-xs text-muted">
                  <th className="px-4 py-2 font-medium">Time</th>
                  <th className="px-4 py-2 font-medium">Severity</th>
                  <th className="px-4 py-2 font-medium">Detection</th>
                  <th className="px-4 py-2 font-medium">Source IP</th>
                  <th className="px-4 py-2 font-medium">Username</th>
                  <th className="px-4 py-2 font-medium">Risk</th>
                  <th className="px-4 py-2 font-medium">Status</th>
                </tr>
              </thead>
              <tbody>
                {data.items.map((alert) => (
                  <tr key={alert.id} className="border-b border-border last:border-0 hover:bg-surface-2/50">
                    <td className="px-4 py-2 text-xs whitespace-nowrap text-muted">{formatDateTime(alert.timestamp)}</td>
                    <td className="px-4 py-2">
                      <SeverityBadge severity={alert.severity} />
                    </td>
                    <td className="px-4 py-2">
                      <Link href={`/alerts/${alert.id}`} className="text-accent hover:underline">
                        {alert.title}
                      </Link>
                      <div className="font-mono text-[11px] text-muted">{alert.rule_id}</div>
                    </td>
                    <td className="px-4 py-2 font-mono text-xs">
                      {alert.source_ip ? (
                        <Link href={`/ip-analysis/${alert.source_ip}`} className="hover:underline">
                          {alert.source_ip}
                        </Link>
                      ) : (
                        "-"
                      )}
                    </td>
                    <td className="px-4 py-2 text-xs">{alert.username || "-"}</td>
                    <td className="px-4 py-2 text-xs tabular-nums">{alert.risk_score}</td>
                    <td className="px-4 py-2">
                      <StatusBadge status={alert.status} />
                    </td>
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
