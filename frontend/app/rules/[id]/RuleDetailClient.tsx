"use client";

import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import { getDetectionRule } from "@/lib/api";
import { useFetch } from "@/lib/useFetch";
import Panel from "@/components/Panel";
import SeverityBadge from "@/components/SeverityBadge";
import { LoadingBlock, ErrorBlock } from "@/components/DataState";

const EXAMPLE_SEQUENCES: Record<string, string> = {
  "AUTH-BRUTE-001": `10:01:00  AUTHENTICATION_FAILURE  198.51.100.7 -> admin
10:01:40  AUTHENTICATION_FAILURE  198.51.100.7 -> admin
10:02:20  AUTHENTICATION_FAILURE  198.51.100.7 -> admin
10:03:00  AUTHENTICATION_FAILURE  198.51.100.7 -> admin
10:03:40  AUTHENTICATION_FAILURE  198.51.100.7 -> admin
                    -> 5 failures / 5 min from one IP -> ALERT`,
  "AUTH-COMP-002": `10:01:12  AUTHENTICATION_FAILURE  admin
10:01:57  AUTHENTICATION_FAILURE  admin
10:02:42  AUTHENTICATION_FAILURE  admin
10:03:27  AUTHENTICATION_FAILURE  admin
10:04:12  AUTHENTICATION_FAILURE  admin
10:04:42  AUTHENTICATION_SUCCESS  admin
                    -> failures then success within 10 min -> INCIDENT`,
  "AUTH-MULTI-003": `10:00:00  AUTHENTICATION_FAILURE  198.51.100.9 -> alice
10:00:20  AUTHENTICATION_FAILURE  198.51.100.9 -> bob
10:00:40  AUTHENTICATION_FAILURE  198.51.100.9 -> carol
10:01:00  AUTHENTICATION_FAILURE  198.51.100.9 -> dave
10:01:20  AUTHENTICATION_FAILURE  198.51.100.9 -> erin
                    -> 5 distinct usernames from one IP -> ALERT`,
  "WEB-SCAN-004": `10:00:00  GET /admin           -> 403
10:00:05  GET /wp-login.php    -> 404
10:00:10  GET /.env            -> 403
10:00:15  GET /config.php      -> 404
   ...    (10+ requests, 5+ distinct paths, one IP)
                    -> ALERT: Potential Web Scanning`,
  "PRIV-ESC-005": `09:40:00  AUTHENTICATION_SUCCESS  alice (no prior admin activity)
09:41:00  ADMIN_ACTION            alice -> grant_admin_role
                    -> first-ever admin action for 'alice' -> ALERT`,
};

export default function RuleDetailClient({ id }: { id: string }) {
  const { data: rule, loading, error } = useFetch(() => getDetectionRule(id), [id]);

  return (
    <div className="space-y-4">
      <Link href="/rules" className="inline-flex items-center gap-1 text-sm text-muted hover:text-foreground">
        <ArrowLeft size={14} /> Back to Detection Rules
      </Link>

      {loading && <LoadingBlock />}
      {error && <ErrorBlock message={error} />}

      {rule && (
        <>
          <div className="flex flex-wrap items-center gap-2">
            <span className="font-mono text-sm text-muted">{rule.id}</span>
            <h1 className="text-lg font-semibold text-foreground">{rule.name}</h1>
            <SeverityBadge severity={rule.severity} />
          </div>

          <Panel title="Description">
            <p className="p-4 text-sm text-foreground">{rule.description}</p>
          </Panel>

          <Panel title="Threshold / Logic">
            <p className="p-4 font-mono text-sm text-foreground">{rule.threshold}</p>
          </Panel>

          {EXAMPLE_SEQUENCES[rule.id] && (
            <Panel title="Example Event Sequence">
              <pre className="overflow-x-auto p-4 font-mono text-xs whitespace-pre text-muted">
                {EXAMPLE_SEQUENCES[rule.id]}
              </pre>
            </Panel>
          )}
        </>
      )}
    </div>
  );
}
