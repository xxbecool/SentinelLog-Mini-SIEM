"use client";

import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import { getAlert } from "@/lib/api";
import { useFetch } from "@/lib/useFetch";
import { formatDateTime } from "@/lib/format";
import Panel from "@/components/Panel";
import SeverityBadge from "@/components/SeverityBadge";
import StatusBadge from "@/components/StatusBadge";
import RiskScoreBar from "@/components/RiskScoreBar";
import { LoadingBlock, ErrorBlock } from "@/components/DataState";

export default function AlertDetailClient({ id }: { id: string }) {
  const { data: alert, loading, error } = useFetch(() => getAlert(id), [id]);

  return (
    <div className="space-y-4">
      <Link href="/alerts" className="inline-flex items-center gap-1 text-sm text-muted hover:text-foreground">
        <ArrowLeft size={14} /> Back to Alerts
      </Link>

      {loading && <LoadingBlock />}
      {error && <ErrorBlock message={error} />}

      {alert && (
        <>
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="text-lg font-semibold text-foreground">{alert.title}</h1>
            <SeverityBadge severity={alert.severity} />
            <StatusBadge status={alert.status} />
          </div>
          <p className="text-sm text-muted">{alert.description}</p>
          {alert.incident_id && (
            <Link
              href={`/incidents/${alert.incident_id}`}
              className="inline-block rounded border border-accent/40 bg-accent/10 px-3 py-1.5 text-sm text-accent hover:bg-accent/20"
            >
              Part of incident {alert.incident_id} -&gt;
            </Link>
          )}

          <Panel title="Detection">
            <div className="grid grid-cols-2 gap-4 p-4 sm:grid-cols-3">
              <div>
                <div className="text-[11px] tracking-wide text-muted uppercase">Rule</div>
                <div className="mt-0.5 font-mono text-sm text-foreground">
                  {alert.rule_id ? (
                    <Link href={`/rules/${alert.rule_id}`} className="text-accent hover:underline">
                      {alert.rule_id}
                    </Link>
                  ) : (
                    "-"
                  )}
                </div>
              </div>
              <div>
                <div className="text-[11px] tracking-wide text-muted uppercase">Source IP</div>
                <div className="mt-0.5 font-mono text-sm">
                  {alert.source_ip ? (
                    <Link href={`/ip-analysis/${alert.source_ip}`} className="text-accent hover:underline">
                      {alert.source_ip}
                    </Link>
                  ) : (
                    "-"
                  )}
                </div>
              </div>
              <div>
                <div className="text-[11px] tracking-wide text-muted uppercase">Username</div>
                <div className="mt-0.5 text-sm">
                  {alert.username ? (
                    <Link href={`/user-analysis/${alert.username}`} className="text-accent hover:underline">
                      {alert.username}
                    </Link>
                  ) : (
                    "-"
                  )}
                </div>
              </div>
              <div>
                <div className="text-[11px] tracking-wide text-muted uppercase">Timestamp</div>
                <div className="mt-0.5 text-sm">{formatDateTime(alert.timestamp)}</div>
              </div>
              <div>
                <div className="text-[11px] tracking-wide text-muted uppercase">Rule-Based Risk Score</div>
                <div className="mt-1">
                  <RiskScoreBar score={alert.risk_score} />
                </div>
              </div>
            </div>
          </Panel>

          {alert.evidence && (
            <Panel title="Evidence">
              <div className="p-4">
                <p className="mb-2 text-xs text-muted">
                  The exact data the rule used to make this decision -- matched event IDs, counts, and thresholds.
                </p>
                <pre className="overflow-x-auto rounded bg-surface-2 p-3 text-xs text-muted">
                  {JSON.stringify(alert.evidence, null, 2)}
                </pre>
              </div>
            </Panel>
          )}
        </>
      )}
    </div>
  );
}
