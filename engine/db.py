"""
Database layer for HxH Coding Trials.
SQLite with connection pooling, migrations, and repository pattern.
"""
import os
import sqlite3
import threading
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Optional

from .migrations import run_migrations


DB_DIR = Path.home() / ".hxh_coding_trials"
DB_PATH = DB_DIR / "hxh_trials.db"
DB_DIR.mkdir(parents=True, exist_ok=True)

_thread_local = threading.local()
_connection_lock = threading.Lock()


def get_connection() -> sqlite3.Connection:
    """Get thread-local database connection."""
    if not hasattr(_thread_local, "conn") or _thread_local.conn is None:
        with _connection_lock:
            conn = sqlite3.connect(DB_PATH, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON")
            conn.execute("PRAGMA journal_mode = WAL")
            _thread_local.conn = conn
    return _thread_local.conn


@contextmanager
def transaction():
    """Context manager for database transactions."""
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise


def init_db() -> None:
    """Initialize database and run migrations."""
    conn = get_connection()
    run_migrations(conn)
    conn.commit()


def close_db() -> None:
    """Close thread-local connection."""
    if hasattr(_thread_local, "conn") and _thread_local.conn is not None:
        _thread_local.conn.close()
        _thread_local.conn = None


def execute(query: str, params: tuple = ()) -> sqlite3.Cursor:
    """Execute a query and return cursor."""
    conn = get_connection()
    return conn.execute(query, params)


def executemany(query: str, params_list: list[tuple]) -> sqlite3.Cursor:
    """Execute many queries."""
    conn = get_connection()
    return conn.executemany(query, params_list)


def fetchone(query: str, params: tuple = ()) -> Optional[sqlite3.Row]:
    """Fetch single row."""
    return execute(query, params).fetchone()


def fetchall(query: str, params: tuple = ()) -> list[sqlite3.Row]:
    """Fetch all rows."""
    return execute(query, params).fetchall()


def fetchone_dict(query: str, params: tuple = ()) -> Optional[dict]:
    """Fetch single row as dict."""
    row = fetchone(query, params)
    return dict(row) if row else None


def fetchall_dict(query: str, params: tuple = ()) -> list[dict]:
    """Fetch all rows as list of dicts."""
    return [dict(row) for row in fetchall(query, params)]


def insert(query: str, params: tuple = ()) -> int:
    """Insert and return last row ID."""
    conn = get_connection()
    cursor = conn.execute(query, params)
    conn.commit()
    return cursor.lastrowid


def update(query: str, params: tuple = ()) -> int:
    """Update and return row count."""
    conn = get_connection()
    cursor = conn.execute(query, params)
    conn.commit()
    return cursor.rowcount


def delete(query: str, params: tuple = ()) -> int:
    """Delete and return row count."""
    conn = get_connection()
    cursor = conn.execute(query, params)
    conn.commit()
    return cursor.rowcount


def table_exists(table_name: str) -> bool:
    """Check if table exists."""
    row = fetchone(
        "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
        (table_name,)
    )
    return row is not None