# Correlation Engine (Phase 4)

Not yet implemented. This directory will hold the logic that groups related
alerts/events (e.g. a brute-force burst followed by a successful login) into
a single `Incident`, rather than leaving an analyst to connect the dots
across separate alerts:

- `engine.py` -- correlation engine entry point
- `rules.py` -- correlation rule definitions

See `docs/siem-concepts.md` for what correlation means in this project.
