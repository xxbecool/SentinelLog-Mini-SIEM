"use client";

import { useState } from "react";
import Link from "next/link";
import { getEvents } from "@/lib/api";
import { useFetch } from "@/lib/useFetch";
import { formatDateTime } from "@/lib/format";
import Panel from "@/components/Panel";
import SeverityBadge from "@/components/SeverityBadge";
import StatusBadge from "@/components/StatusBadge";
import Pagination from "@/components/Pagination";
import { FilterBar, FilterInput, FilterSelect } from "@/components/FilterBar";
import { LoadingBlock, ErrorBlock, EmptyBlock } from "@/components/DataState";

const EVENT_TYPES = [
  "AUTHENTICATION_SUCCESS",
  "AUTHENTICATION_FAILURE",
  "LOGOUT",
  "WEB_REQUEST",
  "DNS_REQUEST",
  "ADMIN_ACTION",
  "FIREWALL_BLOCK",
  "APPLICATION_EVENT",
  "OTHER",
];
const SEVERITIES = ["INFORMATIONAL", "LOW", "MEDIUM", "HIGH", "CRITICAL"];
const RESULTS = ["SUCCESS", "FAILURE", "UNKNOWN"];
const PAGE_SIZE = 25;

export default function EventsPage() {
  const [page, setPage] = useState(1);
  const [eventType, setEventType] = useState("");
  const [severity, setSeverity] = useState("");
  const [result, setResult] = useState("");
  const [sourceIp, setSourceIp] = useState("");
  const [username, setUsername] = useState("");

  const { data, loading, error } = useFetch(
    () =>
      getEvents({
        page,
        page_size: PAGE_SIZE,
        event_type: eventType || undefined,
        severity: severity || undefined,
        result: result || undefined,
        source_ip: sourceIp || undefined,
        username: username || undefined,
      }),
    [page, eventType, severity, result, sourceIp, username]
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
        <h1 className="text-lg font-semibold text-foreground">Security Events</h1>
        <p className="text-sm text-muted">Normalized events from every log source.</p>
      </div>

      <Panel>
        <FilterBar>
          <FilterSelect value={eventType} onChange={resetToFirstPage(setEventType)} options={EVENT_TYPES} placeholder="Event type" />
          <FilterSelect value={severity} onChange={resetToFirstPage(setSeverity)} options={SEVERITIES} placeholder="Severity" />
          <FilterSelect value={result} onChange={resetToFirstPage(setResult)} options={RESULTS} placeholder="Result" />
          <FilterInput value={sourceIp} onChange={resetToFirstPage(setSourceIp)} placeholder="Source IP" />
          <FilterInput value={username} onChange={resetToFirstPage(setUsername)} placeholder="Username" />
        </FilterBar>

        {loading && <LoadingBlock />}
        {error && <ErrorBlock message={error} />}
        {data && data.items.length === 0 && <EmptyBlock />}
        {data && data.items.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border text-left text-xs text-muted">
                  <th className="px-4 py-2 font-medium">Timestamp</th>
                  <th className="px-4 py-2 font-medium">Event Type</th>
                  <th className="px-4 py-2 font-medium">Source</th>
                  <th className="px-4 py-2 font-medium">Username</th>
                  <th className="px-4 py-2 font-medium">Source IP</th>
                  <th className="px-4 py-2 font-medium">Destination</th>
                  <th className="px-4 py-2 font-medium">Severity</th>
                  <th className="px-4 py-2 font-medium">Result</th>
                </tr>
              </thead>
              <tbody>
                {data.items.map((event) => (
                  <tr key={event.id} className="border-b border-border last:border-0 hover:bg-surface-2/50">
                    <td className="px-4 py-2 text-xs whitespace-nowrap text-muted">{formatDateTime(event.timestamp)}</td>
                    <td className="px-4 py-2">
                      <Link href={`/events/${event.id}`} className="text-accent hover:underline">
                        {event.event_type}
                      </Link>
                    </td>
                    <td className="px-4 py-2 text-xs">{event.source}</td>
                    <td className="px-4 py-2 text-xs">{event.username || "-"}</td>
                    <td className="px-4 py-2 font-mono text-xs">{event.source_ip || "-"}</td>
                    <td className="px-4 py-2 font-mono text-xs">{event.destination_ip || "-"}</td>
                    <td className="px-4 py-2">
                      <SeverityBadge severity={event.severity} />
                    </td>
                    <td className="px-4 py-2">
                      <StatusBadge status={event.result} />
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
