"use client";

import Link from "next/link";
import { getDetectionRules } from "@/lib/api";
import { useFetch } from "@/lib/useFetch";
import Panel from "@/components/Panel";
import SeverityBadge from "@/components/SeverityBadge";
import { LoadingBlock, ErrorBlock, EmptyBlock } from "@/components/DataState";

export default function RulesPage() {
  const { data: rules, loading, error } = useFetch(() => getDetectionRules(), []);

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-lg font-semibold text-foreground">Detection Rules</h1>
        <p className="text-sm text-muted">
          Deterministic, rule-based detections -- no black-box scoring. Each rule can be read and verified by hand.
        </p>
      </div>

      <Panel>
        {loading && <LoadingBlock />}
        {error && <ErrorBlock message={error} />}
        {rules && rules.length === 0 && <EmptyBlock message="No rules loaded yet -- ingest some events first." />}
        {rules && rules.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border text-left text-xs text-muted">
                  <th className="px-4 py-2 font-medium">Rule ID</th>
                  <th className="px-4 py-2 font-medium">Name</th>
                  <th className="px-4 py-2 font-medium">Threshold</th>
                  <th className="px-4 py-2 font-medium">Severity</th>
                  <th className="px-4 py-2 font-medium">Status</th>
                </tr>
              </thead>
              <tbody>
                {rules.map((rule) => (
                  <tr key={rule.id} className="border-b border-border last:border-0 hover:bg-surface-2/50">
                    <td className="px-4 py-2 font-mono text-xs">
                      <Link href={`/rules/${rule.id}`} className="text-accent hover:underline">
                        {rule.id}
                      </Link>
                    </td>
                    <td className="px-4 py-2">{rule.name}</td>
                    <td className="px-4 py-2 text-xs text-muted">{rule.threshold}</td>
                    <td className="px-4 py-2">
                      <SeverityBadge severity={rule.severity} />
                    </td>
                    <td className="px-4 py-2 text-xs">
                      <span className={rule.enabled ? "text-sev-low" : "text-muted"}>
                        {rule.enabled ? "● ENABLED" : "○ DISABLED"}
                      </span>
                    </td>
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
