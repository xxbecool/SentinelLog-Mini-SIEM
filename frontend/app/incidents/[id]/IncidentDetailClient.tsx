"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowLeft, Save } from "lucide-react";
import { getDetectionRule, getIncident, updateIncident } from "@/lib/api";
import { useFetch } from "@/lib/useFetch";
import { formatDateTime } from "@/lib/format";
import Panel from "@/components/Panel";
import SeverityBadge from "@/components/SeverityBadge";
import StatusBadge from "@/components/StatusBadge";
import RiskScoreBar from "@/components/RiskScoreBar";
import { LoadingBlock, ErrorBlock } from "@/components/DataState";
import type { DetectionRule, IncidentStatus } from "@/types";

const STATUSES: IncidentStatus[] = ["OPEN", "INVESTIGATING", "CONTAINED", "RESOLVED", "FALSE_POSITIVE"];

export default function IncidentDetailClient({ id }: { id: string }) {
  const { data: incident, loading, error, reload } = useFetch(() => getIncident(id), [id]);
  const [rules, setRules] = useState<DetectionRule[]>([]);
  const [notes, setNotes] = useState("");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!incident) return;
    // Seeds the editable notes textarea from freshly (re)loaded incident data.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    setNotes(incident.notes || "");
    Promise.all(incident.rule_ids.map((ruleId) => getDetectionRule(ruleId).catch(() => null))).then((results) =>
      setRules(results.filter((r): r is DetectionRule => r !== null))
    );
  }, [incident]);

  async function handleStatusChange(status: IncidentStatus) {
    await updateIncident(id, { status });
    reload();
  }

  async function handleSaveNotes() {
    setSaving(true);
    try {
      await updateIncident(id, { notes });
      reload();
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="space-y-4">
      <Link href="/incidents" className="inline-flex items-center gap-1 text-sm text-muted hover:text-foreground">
        <ArrowLeft size={14} /> Back to Incidents
      </Link>

      {loading && <LoadingBlock />}
      {error && <ErrorBlock message={error} />}

      {incident && (
        <>
          <div className="flex flex-wrap items-center gap-2">
            <span className="font-mono text-sm text-muted">{incident.id}</span>
            <h1 className="text-lg font-semibold text-foreground">{incident.title}</h1>
            <SeverityBadge severity={incident.severity} />
          </div>
          {incident.description && <p className="text-sm text-muted">{incident.description}</p>}

          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            <Panel className="p-3">
              <div className="text-[11px] tracking-wide text-muted uppercase">Source</div>
              <div className="mt-1 font-mono text-sm">
                {incident.source_ip ? (
                  <Link href={`/ip-analysis/${incident.source_ip}`} className="text-accent hover:underline">
                    {incident.source_ip}
                  </Link>
                ) : (
                  "-"
                )}
              </div>
            </Panel>
            <Panel className="p-3">
              <div className="text-[11px] tracking-wide text-muted uppercase">User</div>
              <div className="mt-1 text-sm">
                {incident.username ? (
                  <Link href={`/user-analysis/${incident.username}`} className="text-accent hover:underline">
                    {incident.username}
                  </Link>
                ) : (
                  "-"
                )}
              </div>
            </Panel>
            <Panel className="p-3">
              <div className="text-[11px] tracking-wide text-muted uppercase">Risk Score</div>
              <div className="mt-1.5">
                <RiskScoreBar score={incident.risk_score} />
              </div>
            </Panel>
            <Panel className="p-3">
              <div className="text-[11px] tracking-wide text-muted uppercase">Status</div>
              <select
                value={incident.status}
                onChange={(e) => handleStatusChange(e.target.value as IncidentStatus)}
                className="mt-1 w-full rounded border border-border bg-surface-2 px-2 py-1 text-xs text-foreground focus:border-accent focus:outline-none"
              >
                {STATUSES.map((s) => (
                  <option key={s} value={s}>
                    {s.replace("_", " ")}
                  </option>
                ))}
              </select>
            </Panel>
          </div>

          <Panel title="Attack Timeline">
            <ol className="divide-y divide-border">
              {incident.events.map((event) => (
                <li key={event.id} className="flex items-start gap-3 px-4 py-2.5">
                  <span className="w-36 shrink-0 font-mono text-xs text-muted">{formatDateTime(event.timestamp)}</span>
                  <div className="min-w-0 flex-1">
                    <Link href={`/events/${event.id}`} className="text-sm text-foreground hover:text-accent">
                      {event.event_type.replaceAll("_", " ").toLowerCase()}
                    </Link>
                    <span className="ml-2 text-xs text-muted">{event.message}</span>
                  </div>
                  <StatusBadge status={event.result} />
                </li>
              ))}
            </ol>
          </Panel>

          <Panel title="Detection">
            <div className="divide-y divide-border">
              {rules.length === 0 && <div className="p-4 text-sm text-muted">No linked detection rule.</div>}
              {rules.map((rule) => (
                <div key={rule.id} className="p-4">
                  <div className="flex items-center gap-2">
                    <Link href={`/rules/${rule.id}`} className="font-mono text-sm text-accent hover:underline">
                      {rule.id}
                    </Link>
                    <span className="text-sm text-foreground">{rule.name}</span>
                    <SeverityBadge severity={rule.severity} />
                  </div>
                  <p className="mt-1 text-xs text-muted">
                    <span className="font-medium text-foreground">Condition:</span> {rule.threshold}
                  </p>
                </div>
              ))}
            </div>
          </Panel>

          <Panel title="Evidence" action={<span className="text-xs text-muted">{incident.events.length} related events</span>}>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-border text-left text-xs text-muted">
                    <th className="px-4 py-2 font-medium">Timestamp</th>
                    <th className="px-4 py-2 font-medium">Event Type</th>
                    <th className="px-4 py-2 font-medium">Username</th>
                    <th className="px-4 py-2 font-medium">Source IP</th>
                    <th className="px-4 py-2 font-medium">Result</th>
                  </tr>
                </thead>
                <tbody>
                  {incident.events.map((event) => (
                    <tr key={event.id} className="border-b border-border last:border-0 hover:bg-surface-2/50">
                      <td className="px-4 py-2 text-xs whitespace-nowrap text-muted">{formatDateTime(event.timestamp)}</td>
                      <td className="px-4 py-2">
                        <Link href={`/events/${event.id}`} className="text-accent hover:underline">
                          {event.event_type}
                        </Link>
                      </td>
                      <td className="px-4 py-2 text-xs">{event.username || "-"}</td>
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

          <Panel title="Analyst Notes">
            <div className="space-y-2 p-4">
              <textarea
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                rows={4}
                placeholder="Add investigation notes..."
                className="w-full rounded border border-border bg-surface-2 p-2 text-sm text-foreground placeholder:text-muted focus:border-accent focus:outline-none"
              />
              <button
                onClick={handleSaveNotes}
                disabled={saving}
                className="inline-flex items-center gap-1.5 rounded bg-accent px-3 py-1.5 text-xs font-medium text-white hover:bg-accent/90 disabled:opacity-50"
              >
                <Save size={13} /> {saving ? "Saving..." : "Save Notes"}
              </button>
            </div>
          </Panel>
        </>
      )}
    </div>
  );
}
