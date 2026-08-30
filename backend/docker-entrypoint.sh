#!/bin/sh
set -e

python -m app.db_init
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
