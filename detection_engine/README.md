# Detection Engine

Independently-testable, rule-based detection modules. Each rule scans
normalized `SecurityEvent` rows for one suspicious pattern and returns zero
or more `Finding`s (see `base.py`); a rule never writes to the database
itself -- `correlation/engine.py` turns findings into Alerts and Incidents.

| Rule | File | Severity | Threshold |
|---|---|---|---|
| `AUTH-BRUTE-001` Brute Force Detection | `brute_force.py` | HIGH | 5+ failed logins, one IP, 5 min |
| `AUTH-COMP-002` Successful Login After Failed Attempts | `suspicious_login.py` | HIGH | 5+ failures + a success, same account, 10 min |
| `AUTH-MULTI-003` Multiple Account Authentication Attempts | `account_anomaly.py` | MEDIUM/HIGH | 5+ (10+ for HIGH) distinct usernames, one IP, 10 min |
| `WEB-SCAN-004` Web Scanning Detection | `web_attack.py` | MEDIUM | 10+ 403/404s across 5+ paths, one IP, 10 min |
| `PRIV-ESC-005` Potential Privilege Escalation | `privilege_escalation.py` | HIGH | First-ever ADMIN_ACTION for a username |

`risk_score.py` holds the shared, explainable risk-score factors (see
`docs/detection-rules.md` for the reasoning behind each weight);
`registry.py` lists every enabled rule for the correlation engine to run.

None of this is machine learning -- every rule is a deterministic condition
an analyst could (and should be able to) read and verify by hand. See
`backend/tests/test_detection_engine.py` for coverage: each rule fires on
the pattern it targets and stays silent on normal activity.
