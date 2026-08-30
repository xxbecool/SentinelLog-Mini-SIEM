import type { Severity } from "@/types";

const STYLES: Record<Severity, string> = {
  INFORMATIONAL: "bg-sev-informational/15 text-sev-informational border-sev-informational/30",
  LOW: "bg-sev-low/15 text-sev-low border-sev-low/30",
  MEDIUM: "bg-sev-medium/15 text-sev-medium border-sev-medium/30",
  HIGH: "bg-sev-high/15 text-sev-high border-sev-high/30",
  CRITICAL: "bg-sev-critical/15 text-sev-critical border-sev-critical/30",
};

export default function SeverityBadge({ severity }: { severity: Severity | string }) {
  const style = STYLES[severity as Severity] || STYLES.INFORMATIONAL;
  return (
    <span className={`inline-flex items-center rounded border px-1.5 py-0.5 text-[11px] font-medium tracking-wide uppercase ${style}`}>
      {severity}
    </span>
  );
}
