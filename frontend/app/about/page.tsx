import Panel from "@/components/Panel";

const CONCEPTS: { term: string; definition: string }[] = [
  { term: "Log", definition: "A record emitted by a system (an OS, an application, a firewall) describing something that happened. Raw and format-specific." },
  { term: "Security event", definition: "A log entry parsed and given security meaning: who did what, from where, to what, with what result." },
  { term: "Normalization", definition: "Mapping many different raw log formats into one common schema so they can be queried, correlated, and analyzed the same way." },
  { term: "Detection rule", definition: "A specific, documented condition that flags a pattern of events as suspicious -- deterministic and explainable, not a black box." },
  { term: "Correlation", definition: "Grouping multiple related events (and alerts) that tell one story into a single higher-level incident." },
  { term: "Alert", definition: "The output of a detection rule firing: a severity, a title, evidence, and a rule reference." },
  { term: "Incident", definition: "A case an analyst investigates, aggregating one or more alerts and their supporting events with an investigation status." },
  { term: "SIEM", definition: "Security Information and Event Management -- collects logs, normalizes them, stores them centrally, detects patterns, correlates events, and surfaces alerts/incidents." },
  { term: "SIEM vs. IDS", definition: "An IDS inspects live traffic/host activity and alerts at the point of detection. A SIEM ingests logs (an IDS's alerts included) and correlates across many sources over time." },
  { term: "SIEM vs. log management", definition: "Log management collects, stores, and searches logs. A SIEM adds detection logic, correlation, alerting, and an investigation workflow on top." },
  { term: "False positive", definition: "A detection rule firing on activity that turns out to be legitimate. Rule-based detection always has a false-positive rate." },
  { term: "Detection engineering", definition: "Designing, testing, and tuning detection rules: choosing thresholds, defining evidence, and validating a rule against the pattern it targets." },
  { term: "Event enrichment", definition: "Adding context to an event/alert beyond the raw log -- e.g. a risk score, or an IP's prior alert history." },
];

export default function AboutPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-lg font-semibold text-foreground">About SentinelLog</h1>
        <p className="text-sm text-muted">Security Log Analyzer &amp; Mini SIEM -- a portfolio project.</p>
      </div>

      <Panel title="What this demonstrates">
        <p className="p-4 text-sm text-muted">
          SentinelLog exists to show a working, end-to-end SOC pipeline: raw security logs go in, normalized events
          come out, rule-based detection flags suspicious patterns, correlation groups related events into incidents,
          and an analyst investigates from there. It is deliberately not a generic analytics dashboard -- the
          detection and investigation workflow is the point.
        </p>
      </Panel>

      <Panel title="SIEM Concepts">
        <dl className="divide-y divide-border">
          {CONCEPTS.map((c) => (
            <div key={c.term} className="px-4 py-3">
              <dt className="text-sm font-semibold text-foreground">{c.term}</dt>
              <dd className="mt-0.5 text-sm text-muted">{c.definition}</dd>
            </div>
          ))}
        </dl>
      </Panel>

      <Panel title="Limitations">
        <ul className="list-disc space-y-1.5 p-4 pl-8 text-sm text-muted">
          <li>This is not a production SIEM.</li>
          <li>Detection is rule-based, not ML/AI-based, and can produce false positives.</li>
          <li>It does not replace a professional SIEM platform (Splunk, Elastic Security, Microsoft Sentinel, etc).</li>
          <li>The public demo uses synthetic data, clearly labeled as such.</li>
          <li>It does not perform automated incident response.</li>
          <li>Detection is not guaranteed to catch real attacks.</li>
        </ul>
      </Panel>

      <Panel title="Disclaimer">
        <p className="p-4 text-sm text-muted">
          SentinelLog is an educational/portfolio project. It is not intended for use as a production security
          monitoring system and comes with no warranty or guarantee of detection accuracy.
        </p>
      </Panel>
    </div>
  );
}
