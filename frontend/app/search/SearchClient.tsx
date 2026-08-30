"use client";

import { useSearchParams } from "next/navigation";
import Link from "next/link";
import { search } from "@/lib/api";
import { useFetch } from "@/lib/useFetch";
import { formatDateTime } from "@/lib/format";
import Panel from "@/components/Panel";
import SeverityBadge from "@/components/SeverityBadge";
import StatusBadge from "@/components/StatusBadge";
import { LoadingBlock, ErrorBlock, EmptyBlock } from "@/components/DataState";

export default function SearchClient() {
  const searchParams = useSearchParams();
  const q = searchParams.get("q") || "";

  const { data, loading, error } = useFetch(() => search(q), [q]);

  if (!q) {
    return <p className="text-sm text-muted">Enter a search term in the header above.</p>;
  }

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-lg font-semibold text-foreground">
          Search results for <span className="font-mono text-accent">&quot;{q}&quot;</span>
        </h1>
        <p className="text-sm text-muted">Matches across events, alerts, and incidents.</p>
      </div>

      {loading && <LoadingBlock />}
      {error && <ErrorBlock message={error} />}

      {data && (
        <>
          <Panel title={`Incidents (${data.incidents.length})`}>
            {data.incidents.length === 0 && <EmptyBlock />}
            {data.incidents.map((incident) => (
              <Link key={incident.id} href={`/incidents/${incident.id}`} className="flex items-center justify-between border-b border-border px-4 py-2.5 last:border-0 hover:bg-surface-2/50">
                <span className="flex items-center gap-2">
                  <span className="font-mono text-xs text-muted">{incident.id}</span>
                  <span className="text-sm text-foreground">{incident.title}</span>
                </span>
                <SeverityBadge severity={incident.severity} />
              </Link>
            ))}
          </Panel>

          <Panel title={`Alerts (${data.alerts.length})`}>
            {data.alerts.length === 0 && <EmptyBlock />}
            {data.alerts.map((alert) => (
              <Link key={alert.id} href={`/alerts/${alert.id}`} className="flex items-center justify-between border-b border-border px-4 py-2.5 last:border-0 hover:bg-surface-2/50">
                <span className="text-sm text-foreground">{alert.title}</span>
                <span className="flex items-center gap-2">
                  <SeverityBadge severity={alert.severity} />
                  <StatusBadge status={alert.status} />
                </span>
              </Link>
            ))}
          </Panel>

          <Panel title={`Events (${data.events.length})`}>
            {data.events.length === 0 && <EmptyBlock />}
            {data.events.map((event) => (
              <Link key={event.id} href={`/events/${event.id}`} className="flex items-center justify-between border-b border-border px-4 py-2.5 last:border-0 hover:bg-surface-2/50">
                <span className="flex items-center gap-3">
                  <span className="text-xs text-muted">{formatDateTime(event.timestamp)}</span>
                  <span className="text-sm text-foreground">{event.event_type}</span>
                </span>
                <SeverityBadge severity={event.severity} />
              </Link>
            ))}
          </Panel>
        </>
      )}
    </div>
  );
}
