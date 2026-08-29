# Parsers

Source-specific log parsers that convert raw log lines into a framework-free
`ParsedEvent` (see `base.py`) -- the same normalized shape regardless of which
source produced the line. Nothing here depends on FastAPI or SQLAlchemy;
callers (the demo generator today) are responsible for turning a `ParsedEvent`
into a `SecurityEvent` row.

- `base.py` -- `LogParser` interface and the `ParsedEvent` dataclass
- `linux_auth.py` -- SSH/Linux authentication log lines (failed/accepted
  password, invalid user), with optional syslog-prefix timestamp parsing
- `web_server.py` -- Combined Log Format web server access logs
- `firewall.py` -- a simple synthetic firewall log format (BLOCK/ALLOW)

See `backend/tests/test_parsers.py` for coverage: a valid line, a failed
auth, a successful auth, an invalid user, and a malformed/unrecognized line
for each parser (malformed input returns `None`, it never raises).
