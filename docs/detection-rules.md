# Detection Rules

Every rule is deterministic and explainable: given the same events, it always
produces the same result, and an analyst can read the rule's source (in
`detection_engine/`) and know exactly why it fired. None of this is machine
learning -- see `docs/siem-concepts.md` for why that distinction matters.

## AUTH-BRUTE-001 -- Brute Force Detection

- **Threshold**: 5+ failed logins from the same source IP within 5 minutes
- **Severity**: HIGH
- **Why HIGH**: a sustained, automated password-guessing attempt is a serious
  precursor to compromise, even before any login succeeds.
- **File**: `detection_engine/brute_force.py`

```text
10:01:00  AUTHENTICATION_FAILURE  198.51.100.7 -> admin
10:01:40  AUTHENTICATION_FAILURE  198.51.100.7 -> admin
10:02:20  AUTHENTICATION_FAILURE  198.51.100.7 -> admin
10:03:00  AUTHENTICATION_FAILURE  198.51.100.7 -> admin
10:03:40  AUTHENTICATION_FAILURE  198.51.100.7 -> admin
                    -> 5 failures / 5 min from one IP -> ALERT
```

## AUTH-COMP-002 -- Successful Login After Failed Attempts

- **Threshold**: 5+ failed logins against one account, followed by a
  successful login for that same account, within 10 minutes
- **Severity**: HIGH
- **Why HIGH, and why not "confirmed compromise"**: this pattern is
  consistent with a brute-force attempt that eventually succeeded, but a
  legitimate user who mistypes their password five times before getting it
  right produces the exact same shape. The rule (and the UI) call it
  "Possible Account Compromise" -- a potentially suspicious sequence, not a
  verdict.
- **File**: `detection_engine/suspicious_login.py`
- **This is the flagship correlation case**: these six events aren't left as
  six separate rows -- see [Correlation](#correlation) below.

```text
10:01:12  AUTHENTICATION_FAILURE  admin
10:01:57  AUTHENTICATION_FAILURE  admin
10:02:42  AUTHENTICATION_FAILURE  admin
10:03:27  AUTHENTICATION_FAILURE  admin
10:04:12  AUTHENTICATION_FAILURE  admin
10:04:42  AUTHENTICATION_SUCCESS  admin
                    -> failures then success within 10 min -> INCIDENT
```

## AUTH-MULTI-003 -- Multiple Account Authentication Attempts

- **Threshold**: 5+ distinct usernames authenticated against from the same
  source IP within 10 minutes
- **Severity**: MEDIUM, escalating to HIGH at 10+ distinct usernames
- **Why this severity curve**: one IP touching a handful of accounts could be
  a shared workstation; one IP touching a dozen looks like credential
  stuffing or username enumeration.
- **File**: `detection_engine/account_anomaly.py`

```text
10:00:00  AUTHENTICATION_FAILURE  198.51.100.9 -> alice
10:00:20  AUTHENTICATION_FAILURE  198.51.100.9 -> bob
10:00:40  AUTHENTICATION_FAILURE  198.51.100.9 -> carol
10:01:00  AUTHENTICATION_FAILURE  198.51.100.9 -> dave
10:01:20  AUTHENTICATION_FAILURE  198.51.100.9 -> erin
                    -> 5 distinct usernames from one IP -> ALERT
```

## WEB-SCAN-004 -- Web Scanning Detection

- **Threshold**: 10+ requests returning 403/404, across 5+ distinct paths,
  from one source IP within 10 minutes
- **Severity**: MEDIUM
- **Why MEDIUM**: it's a strong signal of automated reconnaissance, but on
  its own it hasn't gained access to anything -- it's a precursor worth an
  analyst's attention, not yet an active compromise.
- **Detection only**: this rule logs and flags the pattern; it does not
  simulate or attempt any exploitation.
- **File**: `detection_engine/web_attack.py`

```text
10:00:00  GET /admin           -> 403
10:00:05  GET /wp-login.php    -> 404
10:00:10  GET /.env            -> 403
10:00:15  GET /config.php      -> 404
   ...    (10+ requests, 5+ distinct paths, one IP)
                    -> ALERT: Potential Web Scanning
```

## PRIV-ESC-005 -- Potential Privilege Escalation

- **Threshold**: a username's first-ever `ADMIN_ACTION` event (no prior
  privileged activity in its history)
- **Severity**: HIGH
- **Why HIGH**: a previously normal account suddenly exercising admin access
  is one of the highest-value signals a SIEM can surface, whether it's an
  attacker who has taken over the account or a misconfigured permission grant.
- **File**: `detection_engine/privilege_escalation.py`

```text
09:40:00  AUTHENTICATION_SUCCESS  alice (no prior admin activity)
09:41:00  ADMIN_ACTION            alice -> grant_admin_role
                    -> first-ever admin action for 'alice' -> ALERT
```

## Rule-Based Risk Score

Every alert and incident carries a risk score (0-100), computed by summing
fixed, documented point values -- not by any model or AI (see
`detection_engine/risk_score.py`):

| Factor | Points |
|---|---|
| Failed authentication (per failure, capped) | +10 |
| Suspicious IP behavior | +20 |
| Multiple accounts targeted | +20 |
| Successful login after brute force | +40 |
| Unexpected privileged action | +40 |

The score is capped at 100 and always traceable: an alert's `evidence` field
records exactly which factors contributed.

## Correlation

`AUTH-COMP-002`, `AUTH-MULTI-003`, and `WEB-SCAN-004` all produce findings
backed by 2+ related events; `correlation/engine.py` groups those events into
a single `Incident` (linked via `incident_events`) rather than leaving an
analyst to notice the pattern across separate alerts. `AUTH-BRUTE-001`'s
condition is a strict generalization of the other two auth rules -- a burst
of failures that also ends in a success, or also spans many usernames, would
otherwise trigger a second, redundant "brute force" story for the same
events. The correlation engine's rule ordering makes the richer finding win:
see `_BRUTE_FORCE_DEFERS_TO` in `correlation/engine.py`.

`backend/tests/test_correlation.py` verifies the flagship case directly: five
failed logins plus one successful login in, exactly one incident out.
