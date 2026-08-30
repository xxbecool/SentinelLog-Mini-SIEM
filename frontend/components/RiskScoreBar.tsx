function colorFor(score: number): string {
  if (score >= 80) return "bg-sev-critical";
  if (score >= 60) return "bg-sev-high";
  if (score >= 30) return "bg-sev-medium";
  return "bg-sev-low";
}

export default function RiskScoreBar({ score }: { score: number }) {
  const clamped = Math.max(0, Math.min(100, score));
  return (
    <div className="flex items-center gap-2">
      <div className="h-1.5 w-24 overflow-hidden rounded-full bg-surface-2">
        <div className={`h-full ${colorFor(clamped)}`} style={{ width: `${clamped}%` }} />
      </div>
      <span className="text-xs tabular-nums text-muted">{clamped}/100</span>
    </div>
  );
}
