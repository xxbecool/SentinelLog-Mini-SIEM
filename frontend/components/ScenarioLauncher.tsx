"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Zap } from "lucide-react";
import { getScenarios, runScenario } from "@/lib/api";
import { useFetch } from "@/lib/useFetch";
import { LoadingBlock, ErrorBlock } from "./DataState";

export default function ScenarioLauncher() {
  const router = useRouter();
  const { data: scenarios, loading, error } = useFetch(() => getScenarios(), []);
  const [runningId, setRunningId] = useState<string | null>(null);
  const [result, setResult] = useState<string | null>(null);

  async function handleRun(scenarioId: string) {
    setRunningId(scenarioId);
    setResult(null);
    try {
      const outcome = await runScenario(scenarioId);
      const incidentId = outcome.alerts.find((a) => a.incident_id)?.incident_id;
      if (incidentId) {
        setResult(`Created incident ${incidentId} -- opening it now.`);
        setTimeout(() => router.push(`/incidents/${incidentId}`), 900);
      } else if (outcome.alerts.length > 0) {
        setResult(`Created ${outcome.alerts.length} alert(s) from ${outcome.events_created} events.`);
      } else {
        setResult(`Injected ${outcome.events_created} events (no new alert -- likely already covered).`);
      }
    } catch {
      setResult("Failed to run scenario.");
    } finally {
      setRunningId(null);
    }
  }

  if (loading) return <LoadingBlock label="Loading scenarios..." />;
  if (error || !scenarios) return <ErrorBlock message="Could not load demo scenarios." />;

  return (
    <div className="p-4">
      <p className="mb-3 text-xs text-muted">
        SIMULATED SECURITY SCENARIO -- inject one instance of an attack pattern and watch it get detected and
        correlated in real time.
      </p>
      <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
        {scenarios.map((scenario) => (
          <button
            key={scenario.id}
            onClick={() => handleRun(scenario.id)}
            disabled={runningId !== null}
            className="flex flex-col items-start gap-1 rounded border border-border bg-surface-2 p-3 text-left transition-colors hover:border-accent disabled:opacity-50"
          >
            <span className="flex items-center gap-1.5 text-sm font-medium text-foreground">
              <Zap size={14} className="text-accent" />
              {runningId === scenario.id ? "Running..." : scenario.title}
            </span>
            <span className="text-xs text-muted">{scenario.description}</span>
          </button>
        ))}
      </div>
      {result && <p className="mt-3 text-xs text-accent">{result}</p>}
    </div>
  );
}
