"""
Repository layer for HxH Coding Trials.
Handles all database operations for users, progress, projects, notes, achievements.
"""
import json
from datetime import datetime, timezone
from typing import Any

from .db import delete, fetchall_dict, fetchone_dict, get_connection, insert, update

# Lazy imports to avoid circular dependency
def _get_core():
    from .core import LEVELS, TRIALS, current_level, ordered_trial_sequence
    return LEVELS, TRIALS, ordered_trial_sequence, current_level


# =============================================================================
# Trial Progress Repository
# =============================================================================

def get_trial_progress(user_id: int, lang: str) -> dict[int, dict[str, Any]]:
    """Get all trial progress for a user in a language."""
    rows = fetchall_dict(
        """
        SELECT trial_num, passed, attempts, first_passed_at, last_attempt_at
        FROM trial_progress WHERE user_id = ? AND lang = ?
        """,
        (user_id, lang)
    )
    return {
        row["trial_num"]: {
            "passed": bool(row["passed"]),
            "attempts": row["attempts"],
            "first_passed_at": row["first_passed_at"],
            "last_attempt_at": row["last_attempt_at"],
        }
        for row in rows
    }


def get_trial_progress_full(user_id: int) -> dict[str, dict[int, dict[str, Any]]]:
    """Get trial progress for all languages."""
    result: dict[str, dict[int, dict[str, Any]]] = {}
    for lang in ["python", "c", "java"]:
        result[lang] = get_trial_progress(user_id, lang)
    return result


def mark_trial_passed(user_id: int, lang: str, trial_num: int, first_try: bool = False) -> dict[str, Any]:
    """Mark a trial as passed, update XP, streak, achievements."""
    now = datetime.now(timezone.utc).isoformat()

    # Check existing progress
    existing = fetchone_dict(
        "SELECT passed, attempts FROM trial_progress WHERE user_id = ? AND lang = ? AND trial_num = ?",
        (user_id, lang, trial_num)
    )

    if existing and existing["passed"]:
        return {"ok": False, "error": "Trial already passed"}

    attempts = (existing["attempts"] if existing else 0) + 1

    if existing:
        update(
            """
            UPDATE trial_progress SET passed = 1, attempts = ?, first_passed_at = ?, last_attempt_at = ?
            WHERE user_id = ? AND lang = ? AND trial_num = ?
            """,
            (attempts, now, now, user_id, lang, trial_num)
        )
    else:
        insert(
            """
            INSERT INTO trial_progress (user_id, lang, trial_num, passed, attempts, first_passed_at, last_attempt_at)
            VALUES (?, ?, ?, 1, ?, ?, ?)
            """,
            (user_id, lang, trial_num, attempts, now, now)
        )

    # Update user XP
    xp_gained = 100 + (50 if first_try else 0)
    new_xp = update_user_xp(user_id, xp_gained)

    # Update streak
    update_streak(user_id)

    # Check for level completion achievements
    check_level_achievements(user_id, lang)

    # Return updated progress
    progress = get_trial_progress(user_id, lang)
    return {
        "ok": True,
        "xp_gained": xp_gained,
        "total_xp": new_xp,
        "progress": progress,
        "first_try": first_try,
    }


def record_trial_attempt(user_id: int, lang: str, trial_num: int) -> None:
    """Record a trial attempt (failed)."""
    now = datetime.now(timezone.utc).isoformat()

    existing = fetchone_dict(
        "SELECT attempts FROM trial_progress WHERE user_id = ? AND lang = ? AND trial_num = ?",
        (user_id, lang, trial_num)
    )

    if existing:
        update(
            "UPDATE trial_progress SET attempts = ?, last_attempt_at = ? WHERE user_id = ? AND lang = ? AND trial_num = ?",
            (existing["attempts"] + 1, now, user_id, lang, trial_num)
        )
    else:
        insert(
            "INSERT INTO trial_progress (user_id, lang, trial_num, passed, attempts, last_attempt_at) VALUES (?, ?, ?, 0, 1, ?)",
            (user_id, lang, trial_num, now)
        )


def update_streak(user_id: int) -> None:
    """Update daily streak for user."""
    user = fetchone_dict("SELECT daily_streak, longest_streak, last_active_date FROM users WHERE id = ?", (user_id,))
    if not user:
        return

    today = datetime.now(timezone.utc).date().isoformat()
    last_active = user["last_active_date"]

    if last_active == today:
        return  # Already updated today

    streak = user["daily_streak"] or 0
    longest = user["longest_streak"] or 0
    if last_active:
        last_date = datetime.fromisoformat(last_active).date()
        if (datetime.now(timezone.utc).date() - last_date).days == 1:
            streak += 1
        else:
            streak = 1
    else:
        streak = 1

    longest = max(longest, streak)

    update(
        "UPDATE users SET daily_streak = ?, longest_streak = ?, last_active_date = ? WHERE id = ?",
        (streak, longest, today, user_id)
    )


def check_level_achievements(user_id: int, lang: str) -> list[str]:
    """Check and award level completion achievements."""
    LEVELS, _, _, _ = _get_core()
    new_achievements = []
    progress = get_trial_progress(user_id, lang)

    for level_num, level_data in LEVELS.items():
        if level_num == 0:
            continue
        trial_nums = level_data.get("trials", [])
        if all(progress.get(t, {}).get("passed", False) for t in trial_nums):
            achievement_id = f"level_{level_num}_complete_{lang}"
            existing = fetchone_dict(
                "SELECT id FROM achievements WHERE user_id = ? AND achievement_id = ?",
                (user_id, achievement_id)
            )
            if not existing:
                insert(
                    "INSERT INTO achievements (user_id, achievement_id) VALUES (?, ?)",
                    (user_id, achievement_id)
                )
                new_achievements.append(achievement_id)

    return new_achievements


def get_user_achievements(user_id: int, lang: str | None = None) -> list[dict]:
    """Get all achievements for a user."""
    if lang:
        rows = fetchall_dict(
            "SELECT achievement_id, earned_at FROM achievements WHERE user_id = ? AND achievement_id LIKE ? ORDER BY earned_at DESC",
            (user_id, f"%_{lang}")
        )
    else:
        rows = fetchall_dict(
            "SELECT achievement_id, earned_at FROM achievements WHERE user_id = ? ORDER BY earned_at DESC",
            (user_id,)
        )
    return rows


# =============================================================================
# Project Progress Repository
# =============================================================================

def get_project_progress(user_id: int, lang: str) -> dict[str, dict]:
    """Get all project progress for a user in a language."""
    rows = fetchall_dict(
        """
        SELECT project_id, status, started_at, current_attempt, max_attempts, working_dir, total_time_seconds
        FROM project_progress WHERE user_id = ? AND lang = ?
        """,
        (user_id, lang)
    )
    return {
        row["project_id"]: {
            "status": row["status"],
            "started_at": row["started_at"],
            "current_attempt": row["current_attempt"],
            "max_attempts": row["max_attempts"],
            "working_dir": row["working_dir"],
            "total_time_seconds": row["total_time_seconds"],
        }
        for row in rows
    }


def get_project_progress_all(user_id: int) -> dict[str, dict[str, dict]]:
    """Get project progress for all languages."""
    result = {}
    for lang in ["python", "c", "java"]:
        result[lang] = get_project_progress(user_id, lang)
    return result


def start_project_progress(user_id: int, lang: str, project_id: str, max_attempts: int, working_dir: str) -> dict:
    """Start a project for a user."""
    now = datetime.now(timezone.utc).isoformat()

    existing = fetchone_dict(
        "SELECT * FROM project_progress WHERE user_id = ? AND lang = ? AND project_id = ?",
        (user_id, lang, project_id)
    )

    if existing:
        update(
            "UPDATE project_progress SET status = 'in_progress', working_dir = ? WHERE user_id = ? AND lang = ? AND project_id = ?",
            (working_dir, user_id, lang, project_id)
        )
    else:
        insert(
            """
            INSERT INTO project_progress (user_id, lang, project_id, status, started_at, current_attempt, max_attempts, working_dir, total_time_seconds)
            VALUES (?, ?, ?, 'in_progress', ?, 0, ?, ?, 0)
            """,
            (user_id, lang, project_id, now, max_attempts, working_dir)
        )

    return get_project_progress(user_id, lang).get(project_id, {})


def submit_project_attempt(
    user_id: int, lang: str, project_id: str, attempt_num: int,
    score: float, passed: bool, test_results: dict,
    hints_revealed: list, feedback: dict, time_spent: int = 0
) -> dict:
    """Record a project submission attempt."""
    now = datetime.now(timezone.utc).isoformat()

    # Insert submission record
    insert(
        """
        INSERT INTO submissions (user_id, project_id, lang, attempt_num, score, passed, test_results, hints_revealed, feedback, time_spent_seconds)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id, project_id, lang, attempt_num, score, passed,
            json.dumps(test_results), json.dumps(hints_revealed), json.dumps(feedback), time_spent
        )
    )

    # Update project progress
    status = "passed" if passed else ("exhausted" if attempt_num >= 4 else "graded")

    update(
        """
        UPDATE project_progress
        SET status = ?, current_attempt = ?, total_time_seconds = total_time_seconds + ?
        WHERE user_id = ? AND lang = ? AND project_id = ?
        """,
        (status, attempt_num, time_spent, user_id, lang, project_id)
    )

    # If passed, award XP and check achievements
    if passed:
        xp_gained = 500  # Capstone completion bonus
        new_xp = update_user_xp(user_id, xp_gained)
        update_streak(user_id)

        # Achievement
        achievement_id = f"project_{project_id}_complete_{lang}"
        existing = fetchone_dict(
            "SELECT id FROM achievements WHERE user_id = ? AND achievement_id = ?",
            (user_id, achievement_id)
        )
        if not existing:
            insert(
                "INSERT INTO achievements (user_id, achievement_id) VALUES (?, ?)",
                (user_id, achievement_id)
            )

    return get_project_progress(user_id, lang).get(project_id, {})


def get_submission_history(user_id: int, lang: str, project_id: str) -> list[dict]:
    """Get submission history for a project."""
    rows = fetchall_dict(
        """
        SELECT attempt_num, score, passed, test_results, hints_revealed, feedback, submitted_at, time_spent_seconds
        FROM submissions WHERE user_id = ? AND lang = ? AND project_id = ?
        ORDER BY attempt_num
        """,
        (user_id, lang, project_id)
    )
    for row in rows:
        row["test_results"] = json.loads(row["test_results"]) if row["test_results"] else {}
        row["hints_revealed"] = json.loads(row["hints_revealed"]) if row["hints_revealed"] else []
        row["feedback"] = json.loads(row["feedback"]) if row["feedback"] else {}
    return rows


def get_submissions(user_id: int, project_id: str, lang: str) -> list[dict]:
    """Alias for get_submission_history with different parameter order."""
    return get_submission_history(user_id, lang, project_id)


# =============================================================================
# Notes Repository
# =============================================================================

def get_notes(user_id: int) -> list[dict]:
    """Get all notes for a user."""
    return fetchall_dict(
        "SELECT id, title, content, created_at, updated_at FROM notes WHERE user_id = ? ORDER BY updated_at DESC",
        (user_id,)
    )


def add_note(user_id: int, title: str, content: str) -> dict:
    """Add a new note."""
    now = datetime.now(timezone.utc).isoformat()
    note_id = insert(
        "INSERT INTO notes (user_id, title, content, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
        (user_id, title, content, now, now)
    )
    return {"id": note_id, "title": title, "content": content, "created_at": now, "updated_at": now}


def delete_note(user_id: int, note_id: int) -> bool:
    """Delete a note."""
    return delete("DELETE FROM notes WHERE user_id = ? AND id = ?", (user_id, note_id)) > 0


# =============================================================================
# Migration Helpers (from JSON files)
# =============================================================================

def migrate_from_json(user_id: int, progress_data: dict, project_data: dict, notes_data: list) -> dict:
    """Migrate data from JSON files to database."""
    migrated = {"trials": 0, "projects": 0, "notes": 0}

    # Migrate trial progress
    for lang, trials in progress_data.items():
        if lang not in ["python", "c", "java"]:
            continue
        for trial_str, data in trials.items():
            try:
                trial_num = int(trial_str)
                if data.get("passed"):
                    conn = get_connection()
                    conn.execute(
                        """
                        INSERT OR REPLACE INTO trial_progress
                        (user_id, lang, trial_num, passed, attempts, first_passed_at, last_attempt_at)
                        VALUES (?, ?, ?, 1, ?, ?, ?)
                        """,
                        (
                            user_id, lang, trial_num,
                            data.get("attempts", 1),
                            data.get("passed_at"),
                            data.get("passed_at")
                        )
                    )
                    migrated["trials"] += 1
            except (ValueError, KeyError):
                continue

    # Migrate project progress
    for lang, projects in project_data.items():
        if lang not in ["python", "c", "java"]:
            continue
        for project_id, data in projects.items():
            conn = get_connection()
            conn.execute(
                """
                INSERT OR REPLACE INTO project_progress
                (user_id, lang, project_id, status, started_at, current_attempt, max_attempts, working_dir, total_time_seconds)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id, lang, project_id,
                    data.get("status", "locked"),
                    data.get("started_at"),
                    data.get("current_attempt", 0),
                    data.get("max_attempts", 4),
                    data.get("working_dir"),
                    data.get("total_time_seconds", 0)
                )
            )
            migrated["projects"] += 1

    # Migrate notes
    for note in notes_data:
        conn = get_connection()
        conn.execute(
            """
            INSERT INTO notes (user_id, title, content, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                user_id,
                note.get("title", "Untitled"),
                note.get("content", ""),
                note.get("created_at", datetime.now(timezone.utc).isoformat()),
                note.get("updated_at", datetime.now(timezone.utc).isoformat())
            )
        )
        migrated["notes"] += 1

    conn = get_connection()
    conn.commit()

    return migrated


def update_user_xp(user_id: int, xp_delta: int) -> int:
    """Update user XP and return new total."""
    conn = get_connection()
    conn.execute("UPDATE users SET xp = xp + ? WHERE id = ?", (xp_delta, user_id))
    conn.commit()
    row = fetchone_dict("SELECT xp FROM users WHERE id = ?", (user_id,))
    return row["xp"] if row else 0


def get_user_rank(xp: int, current_level: int = 0) -> str:
    """Calculate rank from XP and current level.

    Uses the same level-aware ranking system as core.get_rank().
    """
    # Import to avoid circular dependency
    from engine.core import get_rank
    return get_rank(xp, current_level)


def refresh_user_rank(user_id: int) -> str:
    """Recalculate and update user rank from XP and current level."""
    user = fetchone_dict("SELECT xp FROM users WHERE id = ?", (user_id,))
    if not user:
        return "Applicant"

    # Get current level (use Python as primary)
    progress = get_trial_progress(user_id, "python")
    from engine.core import current_level
    level = current_level("python", {"python": {str(k): v for k, v in progress.items()}}, user_id)

    rank = get_user_rank(user["xp"], level)
    update("UPDATE users SET rank = ? WHERE id = ?", (rank, user_id))
    return rank