"use client";

import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import { getUserAnalysis } from "@/lib/api";
import { useFetch } from "@/lib/useFetch";
import { formatDateTime, formatNumber, formatRelativeTime } from "@/lib/format";
import Panel from "@/components/Panel";
import StatCard from "@/components/StatCard";
import StatusBadge from "@/components/StatusBadge";
import SeverityBadge from "@/components/SeverityBadge";
import { LoadingBlock, ErrorBlock, EmptyBlock } from "@/components/DataState";

export default function UserDetailClient({ username }: { username: string }) {
  const { data, loading, error } = useFetch(() => getUserAnalysis(username), [username]);

  return (
    <div className="space-y-4">
      <Link href="/user-analysis" className="inline-flex items-center gap-1 text-sm text-muted hover:text-foreground">
        <ArrowLeft size={14} /> Back to User Analysis
      </Link>

      {loading && <LoadingBlock />}
      {error && <ErrorBlock message={error} />}

      {data && (
        <>
          <h1 className="text-lg font-semibold text-foreground">{data.username}</h1>

          <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
            <StatCard label="Successful Logins" value={formatNumber(data.successful_logins)} />
            <StatCard label="Failed Logins" value={formatNumber(data.failed_logins)} tone={data.failed_logins > 0 ? "high" : "default"} />
            <StatCard label="Alerts" value={formatNumber(data.alerts)} tone={data.alerts > 0 ? "high" : "default"} />
            <StatCard label="Last Activity" value={formatRelativeTime(data.last_activity)} />
          </div>

          <Panel title="Source IPs">
            <div className="flex flex-wrap gap-1.5 p-4">
              {data.source_ips.length === 0 && <span className="text-sm text-muted">None observed.</span>}
              {data.source_ips.map((ip) => (
                <Link
                  key={ip}
                  href={`/ip-analysis/${ip}`}
                  className="rounded border border-border bg-surface-2 px-2 py-0.5 font-mono text-xs text-foreground hover:border-accent hover:text-accent"
                >
                  {ip}
                </Link>
              ))}
            </div>
          </Panel>

          <Panel title="Related Incidents">
            {data.incidents.length === 0 && <EmptyBlock message="No incidents for this user." />}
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

          <Panel title="Authentication Timeline">
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-border text-left text-xs text-muted">
                    <th className="px-4 py-2 font-medium">Timestamp</th>
                    <th className="px-4 py-2 font-medium">Event Type</th>
                    <th className="px-4 py-2 font-medium">Source IP</th>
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
                      <td className="px-4 py-2 font-mono text-xs">{event.source_ip || "-"}</td>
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
