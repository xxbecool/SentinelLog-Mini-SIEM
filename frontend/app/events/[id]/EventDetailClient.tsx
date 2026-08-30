"use client";

import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import { getEvent } from "@/lib/api";
import { useFetch } from "@/lib/useFetch";
import { formatDateTime } from "@/lib/format";
import Panel from "@/components/Panel";
import SeverityBadge from "@/components/SeverityBadge";
import StatusBadge from "@/components/StatusBadge";
import { LoadingBlock, ErrorBlock } from "@/components/DataState";

function Field({ label, value }: { label: string; value: React.ReactNode }) {
  return (
    <div>
      <div className="text-[11px] tracking-wide text-muted uppercase">{label}</div>
      <div className="mt-0.5 text-sm text-foreground">{value ?? "-"}</div>
    </div>
  );
}

export default function EventDetailClient({ id }: { id: string }) {
  const { data: event, loading, error } = useFetch(() => getEvent(id), [id]);

  return (
    <div className="space-y-4">
      <Link href="/events" className="inline-flex items-center gap-1 text-sm text-muted hover:text-foreground">
        <ArrowLeft size={14} /> Back to Events
      </Link>

      {loading && <LoadingBlock />}
      {error && <ErrorBlock message={error} />}

      {event && (
        <>
          <div>
            <h1 className="font-mono text-lg font-semibold text-foreground">{event.event_type}</h1>
            <p className="text-sm text-muted">{formatDateTime(event.timestamp)}</p>
          </div>

          <Panel title="Normalized Event">
            <div className="grid grid-cols-2 gap-4 p-4 sm:grid-cols-3">
              <Field label="Event Type" value={event.event_type} />
              <Field label="Source" value={event.source} />
              <Field label="Severity" value={<SeverityBadge severity={event.severity} />} />
              <Field label="Result" value={<StatusBadge status={event.result} />} />
              <Field
                label="Username"
                value={
                  event.username ? (
                    <Link href={`/user-analysis/${event.username}`} className="text-accent hover:underline">
                      {event.username}
                    </Link>
                  ) : (
                    "-"
                  )
                }
              />
              <Field label="Action" value={event.action} />
              <Field
                label="Source IP"
                value={
                  event.source_ip ? (
                    <Link href={`/ip-analysis/${event.source_ip}`} className="font-mono text-accent hover:underline">
                      {event.source_ip}
                    </Link>
                  ) : (
                    "-"
                  )
                }
              />
              <Field label="Source Port" value={event.source_port} />
              <Field label="Destination IP" value={event.destination_ip ? <span className="font-mono">{event.destination_ip}</span> : "-"} />
              <Field label="Destination Port" value={event.destination_port} />
              <Field label="Timestamp" value={formatDateTime(event.timestamp)} />
              <Field label="Ingested At" value={formatDateTime(event.created_at)} />
            </div>
            {event.message && (
              <div className="border-t border-border p-4">
                <div className="text-[11px] tracking-wide text-muted uppercase">Message</div>
                <div className="mt-0.5 text-sm text-foreground">{event.message}</div>
              </div>
            )}
            {event.metadata && Object.keys(event.metadata).length > 0 && (
              <div className="border-t border-border p-4">
                <div className="mb-1 text-[11px] tracking-wide text-muted uppercase">Metadata</div>
                <pre className="overflow-x-auto rounded bg-surface-2 p-2 text-xs text-muted">
                  {JSON.stringify(event.metadata, null, 2)}
                </pre>
              </div>
            )}
          </Panel>

          <Panel title="Original Log">
            <div className="p-4">
              <p className="mb-2 text-xs text-muted">
                The raw, unparsed log line this event was normalized from -- demonstrating the difference between raw
                security data and a normalized security event.
              </p>
              <pre className="overflow-x-auto rounded bg-surface-2 p-3 font-mono text-xs text-foreground">
                {event.raw_log || "(no raw log captured -- ingested as structured JSON)"}
              </pre>
            </div>
          </Panel>
        </>
      )}
    </div>
  );
}
