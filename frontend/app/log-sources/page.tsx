"use client";

import { getLogSources } from "@/lib/api";
import { useFetch } from "@/lib/useFetch";
import { formatNumber, formatRelativeTime } from "@/lib/format";
import Panel from "@/components/Panel";
import StatusBadge from "@/components/StatusBadge";
import { LoadingBlock, ErrorBlock, EmptyBlock } from "@/components/DataState";

export default function LogSourcesPage() {
  const { data: sources, loading, error } = useFetch(() => getLogSources(), []);

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-lg font-semibold text-foreground">Log Sources</h1>
        <p className="text-sm text-muted">Where SentinelLog&apos;s events come from. Demo mode uses synthetic sources.</p>
      </div>

      <Panel>
        {loading && <LoadingBlock />}
        {error && <ErrorBlock message={error} />}
        {sources && sources.length === 0 && <EmptyBlock message="No log sources have sent events yet." />}
        {sources && sources.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border text-left text-xs text-muted">
                  <th className="px-4 py-2 font-medium">Name</th>
                  <th className="px-4 py-2 font-medium">Type</th>
                  <th className="px-4 py-2 font-medium">Status</th>
                  <th className="px-4 py-2 font-medium">Events Received</th>
                  <th className="px-4 py-2 font-medium">Last Event</th>
                </tr>
              </thead>
              <tbody>
                {sources.map((source) => (
                  <tr key={source.id} className="border-b border-border last:border-0 hover:bg-surface-2/50">
                    <td className="px-4 py-2 font-medium text-foreground">{source.name}</td>
                    <td className="px-4 py-2 text-xs text-muted">{source.type}</td>
                    <td className="px-4 py-2">
                      <StatusBadge status={source.status} />
                    </td>
                    <td className="px-4 py-2 tabular-nums">{formatNumber(source.events_received)}</td>
                    <td className="px-4 py-2 text-xs text-muted">{formatRelativeTime(source.last_event)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Panel>
    </div>
  );
}
