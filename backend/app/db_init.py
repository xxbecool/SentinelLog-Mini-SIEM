"""Apply the raw SQL migrations in database/migrations against DATABASE_URL.

This is a deliberately simple stand-in for a real migration tool (e.g. Alembic).
Every migration file must be idempotent (CREATE TABLE/INDEX IF NOT EXISTS) so this
can be run safely every time the container starts.
"""

import pathlib
import sys

import psycopg2

from app.config import get_settings

MIGRATIONS_DIR = pathlib.Path(__file__).resolve().parents[2] / "database" / "migrations"


def main() -> int:
    settings = get_settings()
    dsn = settings.database_url.replace("postgresql+psycopg2://", "postgresql://")
    conn = psycopg2.connect(dsn)
    conn.autocommit = True
    try:
        with conn.cursor() as cursor:
            for migration in sorted(MIGRATIONS_DIR.glob("*.sql")):
                print(f"Applying migration: {migration.name}")
                cursor.execute(migration.read_text())
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
