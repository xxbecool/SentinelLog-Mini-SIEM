# Demo Data & Scenarios

Synthetic demo data generation, always clearly labeled as such -- see the
root README's Demo Mode / Demo Scenarios sections.

- `generator.py` -- generates the baseline dataset (routine logins/logouts,
  web traffic, application events) plus repeated instances of all four
  scenarios, then runs the full detection + correlation pipeline once. Run
  with `PYTHONPATH=backend:. python -m demo.generator` from the repo root.
- `scenarios.py` -- the four named attack scenarios (`brute_force`,
  `account_compromise`, `multi_account`, `web_scanning`) as reusable,
  framework-free event sequences. Used by both the bulk generator above and
  the on-demand scenario-launcher API (`backend/app/api/demo.py`,
  `POST /api/demo/scenarios/{id}/run`) that the dashboard's "Demo Scenarios"
  panel calls.

Every IP address used is drawn from an address block reserved for
documentation/example use (RFC 5737, RFC 1918) -- nothing points at real
infrastructure.
