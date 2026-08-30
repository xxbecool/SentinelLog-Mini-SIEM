import type { ReactNode } from "react";

export default function StatCard({
  label,
  value,
  icon,
  tone = "default",
}: {
  label: string;
  value: ReactNode;
  icon?: ReactNode;
  tone?: "default" | "high" | "critical";
}) {
  const valueColor = tone === "critical" ? "text-sev-critical" : tone === "high" ? "text-sev-high" : "text-foreground";
  return (
    <div className="rounded-lg border border-border bg-surface p-4">
      <div className="flex items-center justify-between">
        <span className="text-xs tracking-wide text-muted uppercase">{label}</span>
        {icon}
      </div>
      <div className={`mt-2 text-2xl font-semibold tabular-nums ${valueColor}`}>{value}</div>
    </div>
  );
}
