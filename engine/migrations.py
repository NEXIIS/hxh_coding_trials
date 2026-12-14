"""
Database migrations for HxH Coding Trials.
"""
import sqlite3
from pathlib import Path

MIGRATIONS_DIR = Path(__file__).parent / "migrations"


def get_applied_migrations(conn: sqlite3.Connection) -> set[str]:
    """Get set of already applied migration names."""
    # Create migrations tracking table if not exists
    conn.execute("""
        CREATE TABLE IF NOT EXISTS schema_migrations (
            name TEXT PRIMARY KEY,
            applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    rows = conn.execute("SELECT name FROM schema_migrations").fetchall()
    return {row["name"] for row in rows}


def run_migrations(conn: sqlite3.Connection) -> None:
    """Run all pending migrations."""
    applied = get_applied_migrations(conn)

    # Get all migration files
    migration_files = sorted(MIGRATIONS_DIR.glob("*.sql"))

    for migration_file in migration_files:
        name = migration_file.stem
        if name in applied:
            continue

        print(f"Applying migration: {name}")
        sql = migration_file.read_text(encoding="utf-8")
        conn.executescript(sql)
        conn.execute("INSERT INTO schema_migrations (name) VALUES (?)", (name,))
        conn.commit()
        print(f"Applied migration: {name}")

    if not migration_files:
        print("No migrations found")