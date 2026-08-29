# SIEM Concepts

Short, practical definitions of the terms this project is built around. This is
the vocabulary a SOC analyst or detection engineer uses day to day.

## What is a log?

A record, usually one line of text or one JSON object, emitted by a system
(an OS, an application, a firewall) describing something that happened: a
login attempt, an HTTP request, a blocked connection. Logs are raw and
format-specific -- an SSH log line looks nothing like a firewall log line.

## What is a security event?

A log entry that has been parsed and given security meaning: who did what,
from where, to what, with what result. SentinelLog's `SecurityEvent` schema
(see `backend/app/models/event.py`) is one common shape every log source is
converted into, regardless of its original format.

## What is normalization?

The process of mapping many different raw log formats into one common schema
so they can be queried, correlated, and analyzed the same way. Without
normalization, every new log source would need its own detection logic.

## What is a detection rule?

A specific, documented condition that flags a pattern of events as
suspicious -- e.g. "5+ failed logins from the same source IP within 5
minutes." Rules are deterministic and explainable: given the same events,
they always produce the same result, and an analyst can read the rule and
understand exactly why it fired.

## What is correlation?

Grouping multiple related events (and possibly multiple alerts) that tell
one story into a single higher-level object. Five failed logins followed by
one successful login from the same IP are six individual events, but one
correlated incident: "possible account compromise." Correlation is what
turns a log viewer into a SIEM.

## What is an alert?

The output of a detection rule firing against one or more events: a
severity, a title, the evidence that triggered it, and a rule reference.

## What is an incident?

A case an analyst investigates. An incident aggregates one or more alerts
and their supporting events, carries an investigation status (OPEN,
INVESTIGATING, CONTAINED, RESOLVED, FALSE_POSITIVE), and is the unit of work
in a SOC.

## What is a SIEM?

A Security Information and Event Management system: it collects logs from
many sources, normalizes them, stores them centrally, runs detection rules
against them, correlates related events, and surfaces the results as alerts
and incidents for an analyst to investigate.

## SIEM vs. IDS

An IDS (Intrusion Detection System) inspects live traffic or host activity
in real time and raises an alert at the point of detection, usually scoped
to one sensor. A SIEM is broader: it ingests logs (which may include IDS
alerts as one more data source), retains history, and correlates across
many sources over time.

## SIEM vs. log management

Log management is about collecting, storing, and searching logs. A SIEM
does that too, but adds detection logic, correlation, alerting, and an
investigation workflow on top -- log management answers "what happened?";
a SIEM also tries to answer "should someone look at this?"

## False positives

A detection rule firing on activity that turns out to be legitimate (e.g. a
user who genuinely forgot their password five times). Rule-based detection
always has a false-positive rate; part of detection engineering is tuning
thresholds to balance catching real attacks against alert fatigue. This
project is explicit that its rules can and will produce false positives --
see the root README's Limitations section.

## Detection engineering

The discipline of designing, testing, and tuning detection rules: choosing
thresholds, defining evidence, deciding severity, and validating that a rule
fires on the attack pattern it targets without drowning analysts in noise
for normal behavior.

## Event enrichment

Adding context to an event or alert beyond what the raw log contained --
e.g. attaching a risk score, tagging a source IP with prior alert history,
or linking a username to its recent authentication activity. SentinelLog's
IP and user analysis pages (Phase 6) are a form of enrichment applied at
investigation time.
