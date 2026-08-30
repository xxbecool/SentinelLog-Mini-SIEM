"use client";

import { useState } from "react";
import Link from "next/link";
import { Activity, AlertTriangle, ShieldAlert, Flame, Skull } from "lucide-react";
import { Area, AreaChart, Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { getAlerts, getDashboardSummary, getDashboardTimeline, getTopSourceIPs } from "@/lib/api";
import { useFetch } from "@/lib/useFetch";
import { formatDateTime, formatNumber } from "@/lib/format";
import StatCard from "@/components/StatCard";
import Panel from "@/components/Panel";
import SeverityBadge from "@/components/SeverityBadge";
import StatusBadge from "@/components/StatusBadge";
import ScenarioLauncher from "@/components/ScenarioLauncher";
import { LoadingBlock, ErrorBlock, EmptyBlock } from "@/components/DataState";
import type { Severity } from "@/types";

const RANGES = ["1h", "6h", "24h", "7d"] as const;
const SEVERITIES: Severity[] = ["INFORMATIONAL", "LOW", "MEDIUM", "HIGH", "CRITICAL"];
const SEVERITY_COLORS: Record<Severity, string> = {
  INFORMATIONAL: "var(--sev-informational)",
  LOW: "var(--sev-low)",
  MEDIUM: "var(--sev-medium)",
  HIGH: "var(--sev-high)",
  CRITICAL: "var(--sev-critical)",
};

export default function OverviewPage() {
  const [range, setRange] = useState<(typeof RANGES)[number]>("24h");

  const summary = useFetch(() => getDashboardSummary(), []);
  const timeline = useFetch(() => getDashboardTimeline(range), [range]);
  const topIps = useFetch(() => getTopSourceIPs(8), []);
  const recentAlerts = useFetch(() => getAlerts({ page: 1, page_size: 8 }), []);

  const severityChartData = summary.data
    ? SEVERITIES.map((severity) => ({ severity, count: summary.data!.severity_distribution[severity] ?? 0 }))
    : [];

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-5">
        <StatCard label="Events Today" value={summary.data ? formatNumber(summary.data.events_today) : "-"} icon={<Activity size={16} className="text-muted" />} />
        <StatCard label="Alerts" value={summary.data ? formatNumber(summary.data.alerts) : "-"} icon={<AlertTriangle size={16} className="text-muted" />} />
        <StatCard label="Open Incidents" value={summary.data ? formatNumber(summary.data.open_incidents) : "-"} icon={<ShieldAlert size={16} className="text-muted" />} />
        <StatCard label="High Severity" value={summary.data ? formatNumber(summary.data.high_severity_alerts) : "-"} tone="high" icon={<Flame size={16} className="text-sev-high" />} />
        <StatCard label="Critical Severity" value={summary.data ? formatNumber(summary.data.critical_severity_alerts) : "-"} tone="critical" icon={<Skull size={16} className="text-sev-critical" />} />
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
        <Panel
          title="Event Timeline"
          className="lg:col-span-2"
          action={
            <div className="flex gap-1">
              {RANGES.map((r) => (
                <button
                  key={r}
                  onClick={() => setRange(r)}
                  className={`rounded px-2 py-0.5 text-xs ${range === r ? "bg-accent/20 text-accent" : "text-muted hover:bg-surface-2"}`}
                >
                  {r}
                </button>
              ))}
            </div>
          }
        >
          <div className="h-64 p-4">
            {timeline.loading && <LoadingBlock />}
            {timeline.error && <ErrorBlock message={timeline.error} />}
            {timeline.data && (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={timeline.data}>
                  <defs>
                    <linearGradient id="fillCount" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="var(--accent)" stopOpacity={0.4} />
                      <stop offset="95%" stopColor="var(--accent)" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" vertical={false} />
                  <XAxis
                    dataKey="timestamp"
                    tickFormatter={(v) => new Date(v).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
                    stroke="var(--muted)"
                    fontSize={11}
                    minTickGap={30}
                  />
                  <YAxis stroke="var(--muted)" fontSize={11} allowDecimals={false} width={30} />
                  <Tooltip
                    contentStyle={{ background: "var(--surface-2)", border: "1px solid var(--border)", fontSize: 12 }}
                    labelFormatter={(v) => formatDateTime(v as string)}
                  />
                  <Area type="monotone" dataKey="count" stroke="var(--accent)" fill="url(#fillCount)" strokeWidth={1.5} />
                </AreaChart>
              </ResponsiveContainer>
            )}
          </div>
        </Panel>

        <Panel title="Severity Distribution">
          <div className="h-64 p-4">
            {summary.loading && <LoadingBlock />}
            {summary.data && (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={severityChartData} layout="vertical" margin={{ left: 10 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" horizontal={false} />
                  <XAxis type="number" stroke="var(--muted)" fontSize={11} allowDecimals={false} />
                  <YAxis
                    type="category"
                    dataKey="severity"
                    stroke="var(--muted)"
                    fontSize={10}
                    width={80}
                    tickFormatter={(v) => (v as string).slice(0, 8)}
                  />
                  <Tooltip contentStyle={{ background: "var(--surface-2)", border: "1px solid var(--border)", fontSize: 12 }} />
                  <Bar dataKey="count" radius={[0, 3, 3, 0]}>
                    {severityChartData.map((entry) => (
                      <Cell key={entry.severity} fill={SEVERITY_COLORS[entry.severity]} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            )}
          </div>
        </Panel>
      </div>

      <Panel title="Demo Scenarios">
        <ScenarioLauncher />
      </Panel>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <Panel title="Top Source IPs" action={<Link href="/ip-analysis" className="text-xs text-accent hover:underline">View all</Link>}>
          {topIps.loading && <LoadingBlock />}
          {topIps.error && <ErrorBlock message={topIps.error} />}
          {topIps.data && topIps.data.length === 0 && <EmptyBlock />}
          {topIps.data && topIps.data.length > 0 && (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-border text-left text-xs text-muted">
                    <th className="px-4 py-2 font-medium">IP Address</th>
                    <th className="px-4 py-2 font-medium">Events</th>
                    <th className="px-4 py-2 font-medium">Failed Logins</th>
                    <th className="px-4 py-2 font-medium">Alerts</th>
                    <th className="px-4 py-2 font-medium">Risk</th>
                  </tr>
                </thead>
                <tbody>
                  {topIps.data.map((row) => (
                    <tr key={row.source_ip} className="border-b border-border last:border-0 hover:bg-surface-2/50">
                      <td className="px-4 py-2">
                        <Link href={`/ip-analysis/${row.source_ip}`} className="font-mono text-accent hover:underline">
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

        <Panel title="Recent Alerts" action={<Link href="/alerts" className="text-xs text-accent hover:underline">View all</Link>}>
          {recentAlerts.loading && <LoadingBlock />}
          {recentAlerts.error && <ErrorBlock message={recentAlerts.error} />}
          {recentAlerts.data && recentAlerts.data.items.length === 0 && <EmptyBlock />}
          {recentAlerts.data && recentAlerts.data.items.length > 0 && (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-border text-left text-xs text-muted">
                    <th className="px-4 py-2 font-medium">Time</th>
                    <th className="px-4 py-2 font-medium">Severity</th>
                    <th className="px-4 py-2 font-medium">Detection</th>
                    <th className="px-4 py-2 font-medium">Source IP</th>
                    <th className="px-4 py-2 font-medium">Status</th>
                  </tr>
                </thead>
                <tbody>
                  {recentAlerts.data.items.map((alert) => (
                    <tr key={alert.id} className="border-b border-border last:border-0 hover:bg-surface-2/50">
                      <td className="px-4 py-2 text-xs text-muted whitespace-nowrap">{formatDateTime(alert.timestamp)}</td>
                      <td className="px-4 py-2">
                        <SeverityBadge severity={alert.severity} />
                      </td>
                      <td className="px-4 py-2">
                        <Link href={`/alerts/${alert.id}`} className="text-accent hover:underline">
                          {alert.title}
                        </Link>
                      </td>
                      <td className="px-4 py-2 font-mono text-xs">{alert.source_ip || "-"}</td>
                      <td className="px-4 py-2">
                        <StatusBadge status={alert.status} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Panel>
      </div>
    </div>
  );
}
