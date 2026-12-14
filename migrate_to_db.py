#!/usr/bin/env python3
"""
Migration script to import existing JSON data (progress.json, project_progress.json, notes.json)
into the SQLite database for the first registered user.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from engine import auth
from engine import repositories as repos
from engine.db import init_db


def load_json_file(path):
    """Load JSON file, return empty dict/list if not found or invalid."""
    if not os.path.exists(path):
        return None
    try:
        with open(path, encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return None
            return json.loads(content)
    except (json.JSONDecodeError, OSError):
        return None


def migrate():
    print("=== HxH Coding Trials Database Migration ===\n")

    # Initialize database
    print("Initializing database...")
    init_db()
    print("Database initialized.\n")

    # Check if there are any users
    from engine.db import fetchone_dict
    user_count = fetchone_dict("SELECT COUNT(*) as count FROM users")
    if user_count["count"] > 0:
        print(f"Database already has {user_count['count']} user(s).")
        response = input("Do you want to create a new user for migration? (y/n): ")
        if response.lower() != 'y':
            print("Migration cancelled.")
            return

    # Load existing JSON data
    print("Loading existing JSON data...")
    progress_data = load_json_file("progress.json") or {}
    project_data = load_json_file("project_progress.json") or {}
    notes_data = load_json_file("notes.json") or []

    print(f"  Trials progress: {sum(len(v) for v in progress_data.values())} entries")
    print(f"  Project progress: {sum(len(v) for v in project_data.values())} entries")
    print(f"  Notes: {len(notes_data)} entries\n")

    # Get username for migration
    username = input("Enter username for the migrated account: ").strip()
    if not username:
        print("Username required.")
        return

    password = input("Enter password: ").strip()
    if not password:
        print("Password required.")
        return

    # Register user
    print(f"\nRegistering user '{username}'...")
    result = auth.register_user(username, password)
    if not result["ok"]:
        print(f"Registration failed: {result['error']}")
        return

    user_id = result["user_id"]
    print(f"User created with ID: {user_id}")

    # Migrate data
    print("\nMigrating data...")
    migrated = repos.migrate_from_json(user_id, progress_data, project_data, notes_data)

    print(f"\n=== Migration Complete ===")
    print(f"Trials migrated: {migrated['trials']}")
    print(f"Projects migrated: {migrated['projects']}")
    print(f"Notes migrated: {migrated['notes']}")

    # Verify
    print("\nVerifying migration...")
    for lang in ["python", "c", "java"]:
        progress = repos.get_trial_progress(user_id, lang)
        passed = len([k for k, v in progress.items() if v.get("passed")])
        total = len(progress)
        print(f"  {lang}: {passed}/{total} trials passed")

    notes = repos.get_notes(user_id)
    print(f"  Notes: {len(notes)}")

    print(f"\nYou can now login with:")
    print(f"  python checker.py --login {username} {password}")
    print(f"Or use the GUI with the session token.")


if __name__ == "__main__":
    migrate()