# Parsers (Phase 2)

Not yet implemented. This directory will hold source-specific log parsers that
convert raw log lines into the normalized `SecurityEvent` schema defined in
`backend/app/models/event.py`:

- `base.py` -- shared parser interface
- `linux_auth.py` -- Linux authentication log parser (successful/failed SSH
  auth, invalid user)
- `web_server.py` -- web server access log parser
- `firewall.py` -- firewall log parser

Each parser will ship with unit tests covering a valid log, a failed-auth
log, a successful-auth log, an invalid log, and a malformed log.
