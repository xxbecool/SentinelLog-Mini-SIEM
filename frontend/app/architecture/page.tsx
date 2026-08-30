import Panel from "@/components/Panel";

const STAGES = [
  { name: "Log Sources", detail: "Linux auth, web server, firewall, application, and the demo generator -- each treated as untrusted, arbitrarily-formatted input." },
  { name: "Log Ingestion", detail: "POST /api/logs accepts structured JSON events, validated with Pydantic and authenticated with an API key." },
  { name: "Log Parser", detail: "Source-specific parsers (parsers/) turn one raw log line into structured fields -- e.g. extracting username and source IP from an SSH \"Failed password\" line." },
  { name: "Normalization", detail: "Parsed fields are mapped into one SecurityEvent schema, so every source looks the same to everything downstream." },
  { name: "PostgreSQL", detail: "The system of record for normalized events, alerts, detection rules, incidents, and log source inventory." },
  { name: "Detection Engine", detail: "Independently-testable rules (detection_engine/) scan events for known-suspicious patterns: brute force, account compromise, multi-account attacks, web scanning, privilege escalation." },
  { name: "Correlation", detail: "correlation/engine.py groups related events/alerts that tell one story into a single Incident, instead of leaving an analyst to connect the dots." },
  { name: "Alert", detail: "The output of one detection rule firing: severity, evidence, and a rule reference." },
  { name: "Incident", detail: "The analyst-facing case that aggregates alerts and evidence, with an investigation status." },
  { name: "Analyst Dashboard", detail: "This Next.js UI -- where all of the above is explored and investigated." },
];

export default function ArchitecturePage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-lg font-semibold text-foreground">Architecture</h1>
        <p className="text-sm text-muted">The one pipeline this whole project is built around.</p>
      </div>

      <Panel>
        <div className="space-y-0">
          {STAGES.map((stage, idx) => (
            <div key={stage.name} className="flex gap-4 px-5 py-4">
              <div className="flex flex-col items-center">
                <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-accent/40 bg-accent/10 text-xs font-semibold text-accent">
                  {idx + 1}
                </div>
                {idx < STAGES.length - 1 && <div className="mt-1 w-px flex-1 bg-border" />}
              </div>
              <div className="pb-2">
                <div className="font-mono text-sm font-semibold text-foreground">{stage.name}</div>
                <p className="mt-1 text-sm text-muted">{stage.detail}</p>
              </div>
            </div>
          ))}
        </div>
      </Panel>

      <Panel title="Why this shape">
        <div className="space-y-3 p-4 text-sm text-muted">
          <p>
            Normalization has to exist before parsing, detection, or correlation can be built on top of it -- every
            later stage depends on one consistent event shape, regardless of which log source produced it.
          </p>
          <p>
            Detection and correlation are kept separate on purpose: a detection rule only has to answer &quot;does this
            pattern of events look suspicious?&quot; A rule never writes to the database -- the correlation engine decides
            whether a finding becomes a standalone alert or gets grouped with its evidence into an incident.
          </p>
          <p>
            See <span className="font-mono text-foreground">docs/architecture.md</span> and{" "}
            <span className="font-mono text-foreground">docs/siem-concepts.md</span> in the repository for the full
            write-up, including the reasoning behind each detection rule&apos;s severity.
          </p>
        </div>
      </Panel>
    </div>
  );
}
