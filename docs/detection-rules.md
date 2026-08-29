# Detection Rules

Not yet implemented -- the detection engine is built in Phase 3.

This document will catalog each rule with its ID, description, threshold,
severity, and an example event sequence, e.g.:

```text
AUTH-BRUTE-001
Brute Force Detection

Status:    ENABLED
Threshold: 5 failed logins / 5 minutes, same source IP
Severity:  HIGH
```

Planned rules (see the root README for the full list and rationale):

- `AUTH-BRUTE-001` -- brute force (repeated failed logins from one IP)
- `AUTH-COMP-002` -- successful login after repeated failures
- `AUTH-MULTI-003` -- one IP authenticating against many usernames
- `WEB-SCAN-004` -- repeated 403/404 responses against many paths
- `PRIV-ESC-005` -- privileged action performed by a previously normal user

Each rule will live as its own module under `detection-engine/` and ship with
its own unit tests, independent of the others.
