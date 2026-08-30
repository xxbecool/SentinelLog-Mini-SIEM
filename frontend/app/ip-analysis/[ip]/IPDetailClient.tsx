"use client";

import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import { getIPAnalysis } from "@/lib/api";
import { useFetch } from "@/lib/useFetch";
import { formatDateTime, formatNumber } from "@/lib/format";
import Panel from "@/components/Panel";
import StatCard from "@/components/StatCard";
import StatusBadge from "@/components/StatusBadge";
import SeverityBadge from "@/components/SeverityBadge";
import RiskScoreBar from "@/components/RiskScoreBar";
import { LoadingBlock, ErrorBlock, EmptyBlock } from "@/components/DataState";

export default function IPDetailClient({ ip }: { ip: string }) {
  const { data, loading, error } = useFetch(() => getIPAnalysis(ip), [ip]);

  return (
    <div className="space-y-4">
      <Link href="/ip-analysis" className="inline-flex items-center gap-1 text-sm text-muted hover:text-foreground">
        <ArrowLeft size={14} /> Back to IP Analysis
      </Link>

      {loading && <LoadingBlock />}
      {error && <ErrorBlock message={error} />}

      {data && (
        <>
          <h1 className="font-mono text-lg font-semibold text-foreground">{data.ip}</h1>

          <div className="grid grid-cols-2 gap-3 lg:grid-cols-5">
            <StatCard label="Total Events" value={formatNumber(data.total_events)} />
            <StatCard label="Failed Logins" value={formatNumber(data.failed_logins)} tone={data.failed_logins > 0 ? "high" : "default"} />
            <StatCard label="Successful Logins" value={formatNumber(data.successful_logins)} />
            <StatCard label="Alerts" value={formatNumber(data.alerts)} tone={data.alerts > 0 ? "high" : "default"} />
            <div className="rounded-lg border border-border bg-surface p-4">
              <span className="text-xs tracking-wide text-muted uppercase">Risk Score</span>
              <div className="mt-2">
                <RiskScoreBar score={data.risk_score} />
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
            <Panel title="Related Usernames">
              <div className="flex flex-wrap gap-1.5 p-4">
                {data.usernames.length === 0 && <span className="text-sm text-muted">None observed.</span>}
                {data.usernames.map((u) => (
                  <Link
                    key={u}
                    href={`/user-analysis/${u}`}
                    className="rounded border border-border bg-surface-2 px-2 py-0.5 text-xs text-foreground hover:border-accent hover:text-accent"
                  >
                    {u}
                  </Link>
                ))}
              </div>
            </Panel>
            <Panel title="Related Services (Log Sources)">
              <div className="flex flex-wrap gap-1.5 p-4">
                {data.sources.length === 0 && <span className="text-sm text-muted">None observed.</span>}
                {data.sources.map((s) => (
                  <span key={s} className="rounded border border-border bg-surface-2 px-2 py-0.5 text-xs text-foreground">
                    {s}
                  </span>
                ))}
              </div>
            </Panel>
          </div>

          <Panel title="Related Incidents">
            {data.incidents.length === 0 && <EmptyBlock message="No incidents for this IP." />}
            {data.incidents.length > 0 && (
              <div className="divide-y divide-border">
                {data.incidents.map((incident) => (
                  <Link
                    key={incident.id}
                    href={`/incidents/${incident.id}`}
                    className="flex items-center justify-between px-4 py-2.5 hover:bg-surface-2/50"
                  >
                    <span className="flex items-center gap-2">
                      <span className="font-mono text-xs text-muted">{incident.id}</span>
                      <span className="text-sm text-foreground">{incident.title}</span>
                    </span>
                    <span className="flex items-center gap-2">
                      <SeverityBadge severity={incident.severity} />
                      <StatusBadge status={incident.status} />
                    </span>
                  </Link>
                ))}
              </div>
            )}
          </Panel>

          <Panel title="Event Timeline">
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-border text-left text-xs text-muted">
                    <th className="px-4 py-2 font-medium">Timestamp</th>
                    <th className="px-4 py-2 font-medium">Event Type</th>
                    <th className="px-4 py-2 font-medium">Username</th>
                    <th className="px-4 py-2 font-medium">Result</th>
                  </tr>
                </thead>
                <tbody>
                  {data.recent_events.map((event) => (
                    <tr key={event.id} className="border-b border-border last:border-0 hover:bg-surface-2/50">
                      <td className="px-4 py-2 text-xs whitespace-nowrap text-muted">{formatDateTime(event.timestamp)}</td>
                      <td className="px-4 py-2">
                        <Link href={`/events/${event.id}`} className="text-accent hover:underline">
                          {event.event_type}
                        </Link>
                      </td>
                      <td className="px-4 py-2 text-xs">{event.username || "-"}</td>
                      <td className="px-4 py-2">
                        <StatusBadge status={event.result} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Panel>
        </>
      )}
    </div>
  );
}
