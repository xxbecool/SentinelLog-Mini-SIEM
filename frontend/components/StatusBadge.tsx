const STYLES: Record<string, string> = {
  OPEN: "bg-sev-high/15 text-sev-high border-sev-high/30",
  INVESTIGATING: "bg-accent/15 text-accent border-accent/30",
  CONTAINED: "bg-sev-medium/15 text-sev-medium border-sev-medium/30",
  RESOLVED: "bg-sev-low/15 text-sev-low border-sev-low/30",
  FALSE_POSITIVE: "bg-muted/15 text-muted border-muted/30",
  ONLINE: "bg-sev-low/15 text-sev-low border-sev-low/30",
  OFFLINE: "bg-muted/15 text-muted border-muted/30",
  DEGRADED: "bg-sev-medium/15 text-sev-medium border-sev-medium/30",
  SUCCESS: "bg-sev-low/15 text-sev-low border-sev-low/30",
  FAILURE: "bg-sev-high/15 text-sev-high border-sev-high/30",
  UNKNOWN: "bg-muted/15 text-muted border-muted/30",
};

export default function StatusBadge({ status }: { status: string }) {
  const style = STYLES[status] || STYLES.UNKNOWN;
  return (
    <span className={`inline-flex items-center rounded border px-1.5 py-0.5 text-[11px] font-medium tracking-wide uppercase ${style}`}>
      {status.replace("_", " ")}
    </span>
  );
}
