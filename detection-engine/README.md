# Detection Engine (Phase 3)

Not yet implemented. This directory will hold independently-testable,
rule-based detection modules that scan normalized `SecurityEvent` rows for
suspicious patterns:

- `base.py` -- shared rule interface
- `brute_force.py` -- repeated failed logins from one source IP
- `suspicious_login.py` -- successful login after repeated failures
- `account_anomaly.py` -- one IP authenticating against many usernames
- `web_attack.py` -- web scanning / repeated 403-404 patterns
- `privilege_escalation.py` -- administrative action by a previously normal user

See `docs/detection-rules.md` for the planned rule catalog and
`docs/siem-concepts.md` for the concepts behind detection engineering.
