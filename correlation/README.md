# Correlation Engine

Turns detection findings into `Alert` rows and, when a finding is backed by
two or more related events, an `Incident` row linked to that evidence via
`incident_events`. This is the layer that turns "five failed logins and a
successful login" from six unrelated rows into one investigable case.

- `rules.py` -- the correlation decision (`should_create_incident`): does
  this finding's evidence justify its own case, or is it a single-event alert?
- `engine.py` -- `run_all_rules(db, since=...)`, the entry point that runs
  every rule in `detection_engine/registry.py`, de-duplicates findings that
  overlap an already-recorded alert, and creates the Alert/Incident rows.

See `backend/tests/test_correlation.py` for the flagship case: 5 failed
logins + 1 successful login in, 1 correlated incident out.
