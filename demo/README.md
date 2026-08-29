# Demo Data & Scenarios (Phase 7)

Not yet implemented. This directory will hold the synthetic demo data
generator and predefined attack scenarios that populate the public demo
environment, always clearly labeled as synthetic:

- `generator.py` -- generates a coherent baseline dataset (10,000+ events,
  100+ alerts, 20+ incidents, multiple users/IPs/log sources)
- `scenarios/` -- predefined, on-demand scenarios (brute force, account
  compromise, multi-account attack, web scanning) for the scenario launcher

Demo data is never presented as real security data -- every demo page is
labeled "DEMO MODE -- SYNTHETIC SECURITY DATA".
