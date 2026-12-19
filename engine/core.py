"""
Core engine logic - trial execution, progress tracking, locking, gamification.
This replaces the logic in checker.py but uses data-driven trial definitions.
Supports both file-based (legacy) and database (multi-user) storage.
"""

import argparse
import ast
import contextlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from typing import Any

# Tree-sitter for C/Java function detection
try:
    import tree_sitter_c as tsc
    import tree_sitter_java as tsj
    from tree_sitter import Language, Parser
    TREE_SITTER_AVAILABLE = True
except ImportError:
    TREE_SITTER_AVAILABLE = False

_C_LANGUAGE = None
_JAVA_LANGUAGE = None

from . import auth
from . import repositories as repos
from .loader import get_validation_hint, load_all_trials, load_levels


def _get_c_language():
    global _C_LANGUAGE
    if _C_LANGUAGE is None and TREE_SITTER_AVAILABLE:
        _C_LANGUAGE = Language(tsc.language())
    return _C_LANGUAGE


def _get_java_language():
    global _JAVA_LANGUAGE
    if _JAVA_LANGUAGE is None and TREE_SITTER_AVAILABLE:
        _JAVA_LANGUAGE = Language(tsj.language())
    return _JAVA_LANGUAGE


# Load data-driven definitions
TRIALS = load_all_trials()
LEVELS = load_levels()


def level_for_trial(trial_num):
    for level_num, level in LEVELS.items():
        if trial_num in level["trials"]:
            return level_num
    return None


def is_level_complete(lang, level_num, progress=None, user_id: int | None = None):
    trial_nums = LEVELS[level_num]["trials"]
    if not trial_nums:
        return False
    progress = progress if progress is not None else load_progress_db(user_id)
    passed = progress.get(lang, {})
    # Support both string keys (file-based) and integer keys (database)
    return all(str(t) in passed or t in passed for t in trial_nums)


def current_level(lang, progress=None, user_id: int | None = None):
    """The level currently being worked on: the first incomplete level."""
    progress = progress if progress is not None else load_progress_db(user_id)
    for level_num in sorted(LEVELS):
        if not is_level_complete(lang, level_num, progress, user_id):
            return level_num
    return max(LEVELS)


def ordered_trial_sequence():
    """All trial numbers in play order."""
    sequence = []
    for level_num in sorted(LEVELS):
        sequence.extend(LEVELS[level_num]["trials"])
    return sequence


def previous_trial_in_sequence(trial_num):
    sequence = ordered_trial_sequence()
    if trial_num not in sequence:
        return None
    idx = sequence.index(trial_num)
    return sequence[idx - 1] if idx > 0 else None


def is_unlocked(lang, trial_num, progress=None, user_id: int | None = None):
    if trial_num not in ordered_trial_sequence():
        return False
    prev_trial = previous_trial_in_sequence(trial_num)
    if prev_trial is None:
        return True
    progress = progress if progress is not None else load_progress_db(user_id)
    passed = progress.get(lang, {})
    # Support both string keys (file-based) and integer keys (database)
    return str(prev_trial) in passed or prev_trial in passed


LANG_EXT = {"python": "py", "c": "c", "java": "java"}
LANG_DIR = {"python": "python", "c": "c", "java": "java"}
PROGRESS_FILE = "progress.json"
NOTES_FILE = "notes.json"
LOCK_FILE = ".hxh_lock"


def _progress_file() -> str:
    """Hook for tests to override the progress file path."""
    return PROGRESS_FILE


def _notes_file() -> str:
    """Hook for tests to override the notes file path."""
    return NOTES_FILE


def _lock_file() -> str:
    """Hook for tests to override the lock file path."""
    return LOCK_FILE


@contextlib.contextmanager
def _locked(timeout=5, poll_interval=0.05):
    """Cross-platform file lock using O_CREAT|O_EXCL."""
    deadline = time.time() + timeout
    acquired = False
    while time.time() < deadline:
        try:
            fd = os.open(_lock_file(), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.close(fd)
            acquired = True
            break
        except FileExistsError:
            time.sleep(poll_interval)
    try:
        yield acquired
    finally:
        if acquired:
            try:
                os.remove(_lock_file())
            except OSError:
                pass


def java_class_name(trial_num):
    return f"Trial{trial_num:02d}"


def solution_path_for(lang, trial_num):
    lang_dir = LANG_DIR[lang]
    if lang == "java":
        return os.path.join("solutions", lang_dir, f"{java_class_name(trial_num)}.java")
    ext = LANG_EXT[lang]
    return os.path.join("solutions", lang_dir, f"trial_{trial_num:02d}.{ext}")


# ---------- progress tracking ----------

def load_progress() -> dict[str, dict[str, dict]]:
    path = _progress_file()
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                data: dict[str, dict[str, dict]] = json.load(f)
                return data
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


def save_progress(progress: dict[str, dict[str, dict]]) -> None:
    path = _progress_file()
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(progress, f, indent=2)
    os.replace(tmp_path, path)


def mark_passed(lang: str, trial_num: int) -> tuple[bool, int, bool]:
    """Mark a trial as passed and award XP. Returns (newly_passed, xp_awarded, leveled_up)."""
    with _locked() as acquired:
        if not acquired:
            return False, 0, False
        progress = load_progress()
        progress.setdefault(lang, {})
        key = str(trial_num)

        newly_passed = False
        xp_awarded = 0
        leveled_up = False

        entry = progress[lang].get(key, {})
        is_first_pass = "passed_at" not in entry

        if is_first_pass:
            newly_passed = True
            xp_awarded = 100
            attempts = entry.get("attempts", 1)
            first_try = entry.get("first_try", True)
            if first_try and attempts == 1:
                xp_awarded += 50

            progress[lang][key] = {
                **entry,
                "passed_at": datetime.now(timezone.utc).isoformat(),
                "xp": entry.get("xp", 0) + xp_awarded,
                "first_try": first_try,
            }
            save_progress(progress)

            lvl = level_for_trial(trial_num)
            if lvl is not None and is_level_complete(lang, lvl, progress):
                leveled_up = True
                level_bonus = 500 * lvl
                progress[lang][key]["xp"] += level_bonus
                xp_awarded += level_bonus
                save_progress(progress)

            _update_streak(lang, progress)
            save_progress(progress)

        return newly_passed, xp_awarded, leveled_up


def record_attempt(lang: str, trial_num: int, passed: bool = False) -> int:
    with _locked() as acquired:
        if not acquired:
            return 0
        progress = load_progress()
        progress.setdefault(lang, {})
        key = str(trial_num)

        if key not in progress[lang]:
            progress[lang][key] = {
                "attempts": 0,
                "first_try": True,
            }

        progress[lang][key]["attempts"] = progress[lang][key].get("attempts", 0) + 1
        if passed:
            progress[lang][key]["first_try"] = False
            if progress[lang][key]["attempts"] == 1:
                progress[lang][key]["xp"] = progress[lang][key].get("xp", 0) + 50
        save_progress(progress)
        attempts_val: int = progress[lang][key]["attempts"]
        return attempts_val


# ---------- database-aware progress tracking ----------

def load_progress_db(user_id: int | None) -> dict[str, dict[int, dict[str, Any]]]:
    """Load trial progress from database for a user."""
    if user_id is None:
        # Convert string keys to int for consistency with database version
        file_progress = load_progress()
        result: dict[str, dict[int, dict[str, Any]]] = {}
        for lang, trials in file_progress.items():
            result[lang] = {}
            for k, v in trials.items():
                try:
                    result[lang][int(k)] = v
                except ValueError:
                    # Skip non-numeric keys like "_streak"
                    continue
        return result
    return repos.get_trial_progress_full(user_id)


def mark_passed_db(user_id: int | None, lang: str, trial_num: int) -> tuple[bool, int, bool]:
    """Mark a trial as passed in database. Returns (newly_passed, xp_awarded, leveled_up)."""
    if user_id is None:
        return mark_passed(lang, trial_num)

    # Check if already passed
    progress = repos.get_trial_progress(user_id, lang)
    key = str(trial_num)
    existing = progress.get(key)
    is_first_pass = not existing or not existing.get("passed", False)

    if not is_first_pass:
        return False, 0, False

    # Get attempt info
    attempts = existing.get("attempts", 1) if existing else 1
    first_try = attempts == 1

    # Record in database
    result = repos.mark_trial_passed(user_id, lang, trial_num, first_try=first_try)
    if not result["ok"]:
        return False, 0, False

    # Check for level up (lazy import to avoid circular dependency)
    from .core import LEVELS, current_level as current_level_fn
    new_level = current_level_fn(lang, {lang: {str(k): v for k, v in result["progress"].items()}})
    old_level = current_level_fn(lang, {lang: {str(k): v for k, v in progress.items()}})
    leveled_up = new_level > old_level

    return True, result["xp_gained"], leveled_up


def record_attempt_db(user_id: int | None, lang: str, trial_num: int, passed: bool = False) -> int:
    """Record a trial attempt in database.

    Note: For passed trials, mark_passed_db() already increments the attempt count.
    Only call this for failed attempts (passed=False).
    """
    if user_id is None:
        return record_attempt(lang, trial_num, passed)

    if passed:
        # mark_passed_db already recorded the attempt; don't double-count
        progress = repos.get_trial_progress(user_id, lang)
        return progress.get(trial_num, {}).get("attempts", 1)

    # Only record failed attempts here
    repos.record_trial_attempt(user_id, lang, trial_num)

    progress = repos.get_trial_progress(user_id, lang)
    attempts_val: int = progress.get(trial_num, {}).get("attempts", 1)  # type: ignore[return-value]
    return attempts_val


def get_total_xp_db(user_id: int, lang: str) -> int:
    """Get total XP for user in language."""
    if user_id is None:
        return get_total_xp(lang)
    user = repos.fetchone_dict("SELECT xp FROM users WHERE id = ?", (user_id,))
    return user["xp"] if user else 0


def get_rank_db(user_id: int) -> str:
    """Get user rank from database. Uses new level-aware ranking system."""
    if user_id is None:
        return "Applicant"
    user = repos.fetchone_dict("SELECT xp, rank FROM users WHERE id = ?", (user_id,))
    if not user:
        return "Applicant"

    # Get user's current level (use Python as primary language for rank)
    # We need to determine level from progress - get overall progress
    # For simplicity, use the highest level across all languages
    max_level = 0
    for lang in ["python", "c", "java"]:
        progress = repos.get_trial_progress(user_id, lang)
        level = current_level(lang, {lang: {str(k): v for k, v in progress.items()}}, user_id)
        max_level = max(max_level, level)

    return get_rank(user["xp"], max_level)


def get_achievements_db(user_id: int, lang: str) -> list[dict]:
    """Get achievements from database with name and desc."""
    if user_id is None:
        return get_achievements(lang)

    # Map achievement_id to display info
    ACHIEVEMENT_INFO = {
        "first_blood": {"name": "First Blood", "desc": "Passed your first trial"},
        "polyglot": {"name": "Polyglot", "desc": "Passed Trial 1 in Python, C, and Java"},
        "speedrunner": {"name": "Speedrunner", "desc": "Passed a trial on the first attempt"},
        "persistence": {"name": "Persistence", "desc": "Made 10+ attempts on a single trial"},
        "week_warrior": {"name": "Week Warrior", "desc": "7-day coding streak"},
        "month_master": {"name": "Month Master", "desc": "30-day coding streak"},
        "streak_starter": {"name": "Streak Starter", "desc": "Achieved a 7-day streak (all-time)"},
        "loop_master": {"name": "Loop Master", "desc": "Completed Level 5: Loops"},
        "capstone_champion": {"name": "Capstone Champion", "desc": "Completed Level 10: Capstone"},
        "grandmaster": {"name": "Grandmaster", "desc": "Completed all levels"},
        "xp_1k": {"name": "Rising Star", "desc": "Earned 1,000 XP"},
        "xp_5k": {"name": "Veteran", "desc": "Earned 5,000 XP"},
        "xp_20k": {"name": "Elite", "desc": "Earned 20,000 XP"},
    }

    rows = repos.get_user_achievements(user_id, lang)
    achievements = []
    for row in rows:
        aid = row["achievement_id"]
        info = ACHIEVEMENT_INFO.get(aid, {"name": aid.replace("_", " ").title(), "desc": "Achievement earned"})
        achievements.append({
            "id": aid,
            "name": info["name"],
            "desc": info["desc"],
            "earned_at": row["earned_at"],
        })
    return achievements


def get_streak_db(user_id: int) -> tuple[int, int]:
    """Get streak from database. Returns (current_streak, longest_streak)."""
    if user_id is None:
        return 0, 0
    user = repos.fetchone_dict("SELECT daily_streak, longest_streak FROM users WHERE id = ?", (user_id,))
    if user:
        return user.get("daily_streak", 0), user.get("longest_streak", 0)
    return 0, 0


def show_progress_db(user_id: int) -> None:
    """Show progress for a user from database."""
    if user_id is None:
        show_progress()
        return

    user = auth.get_user_profile(user_id)
    if not user:
        print("User not found")
        return

    total = len(TRIALS)

    # Get Level 0 trial numbers
    level0_trials = LEVELS.get(0, {}).get("trials", [])
    level0_total = len(level0_trials)

    # Check if we can use unicode box drawing chars (Windows cp1252 issue)
    try:
        "▓".encode("cp1252")
        use_unicode = True
    except UnicodeEncodeError:
        use_unicode = False

    print("=== Progress ===\n")
    for lang in ["python", "c", "java"]:
        progress = repos.get_trial_progress(user_id, lang)
        passed = len([k for k, v in progress.items() if v.get("passed")])
        bar_len = 20
        filled = int(bar_len * passed / total) if total else 0
        bar = "#" * filled + "-" * (bar_len - filled)
        pct = int(100 * passed / total) if total else 0

        xp = get_total_xp_db(user_id, lang)
        rank = get_rank_db(user_id)
        current_streak, longest_streak = get_streak_db(user_id)

        # Show Level 0 primer progress if not complete
        if level0_total > 0:
            level0_passed = sum(1 for t in level0_trials if progress.get(t, {}).get("passed") or progress.get(str(t), {}).get("passed"))
            if level0_passed < level0_total:
                primer_bar_len = 15
                primer_filled = int(primer_bar_len * level0_passed / level0_total) if level0_total else 0
                if use_unicode:
                    primer_bar = "▓" * primer_filled + "░" * (primer_bar_len - primer_filled)
                else:
                    primer_bar = "#" * primer_filled + "-" * (primer_bar_len - primer_filled)
                print(f"{lang:8s} Primer: [{primer_bar}] {level0_passed}/{level0_total}  (Level 0)")

        print(f"{lang:8s} [{bar}] {passed}/{total}  ({pct}%)  XP: {xp}  Rank: {rank}  Streak: {current_streak} (best: {longest_streak})")
    print()


def _update_streak(lang, progress):
    today = datetime.now(timezone.utc).date().isoformat()
    streak_key = "_streak"
    progress.setdefault(lang, {})

    if streak_key not in progress[lang]:
        progress[lang][streak_key] = {"current": 0, "longest": 0, "last_date": None}

    streak = progress[lang][streak_key]
    last_date = streak.get("last_date")

    if last_date == today:
        return
    elif last_date == (datetime.fromisoformat(today) - timedelta(days=1)).date().isoformat():
        streak["current"] += 1
    else:
        streak["current"] = 1

    streak["last_date"] = today
    streak["longest"] = max(streak["longest"], streak["current"])


def get_streak(lang, progress=None):
    progress = progress if progress is not None else load_progress()
    streak = progress.get(lang, {}).get("_streak", {"current": 0, "longest": 0})
    return streak["current"], streak["longest"]


def get_total_xp(lang, progress=None):
    progress = progress if progress is not None else load_progress()
    total = 0
    for key, data in progress.get(lang, {}).items():
        if key != "_streak" and isinstance(data, dict):
            total += data.get("xp", 0)
    return total


def get_rank(xp, current_level=0):
    """Get rank based on XP and current level.

    Rank progression now considers both XP milestones and level completion.
    Each level unlocks new rank tiers, providing more granular progression.
    """
    # Level-based rank tiers (more granular, tied to curriculum progress)
    # Level 0 (Primer): Applicant → Initiate
    # Level 1-2: Initiate → Trainee → Aspirant
    # Level 3-4: Aspirant → Candidate → Examinee
    # Level 5-6: Examinee → Examinee+ → Hunter
    # Level 7-8: Hunter → Hunter+ → Pro Hunter
    # Level 9-10: Pro Hunter → Pro Hunter+ → Grandmaster

    if current_level >= 10:
        # Level 10 Capstone
        if xp >= 25000:
            return "Grandmaster"
        elif xp >= 18000:
            return "Pro Hunter+"
        else:
            return "Pro Hunter"
    elif current_level >= 9:
        if xp >= 15000:
            return "Pro Hunter"
        elif xp >= 12000:
            return "Hunter+"
        else:
            return "Hunter"
    elif current_level >= 7:
        if xp >= 10000:
            return "Hunter"
        elif xp >= 7500:
            return "Examinee+"
        else:
            return "Examinee"
    elif current_level >= 5:
        if xp >= 5000:
            return "Examinee"
        elif xp >= 3500:
            return "Candidate"
        else:
            return "Aspirant"
    elif current_level >= 3:
        if xp >= 2000:
            return "Aspirant"
        elif xp >= 1200:
            return "Trainee"
        else:
            return "Initiate"
    elif current_level >= 1:
        if xp >= 600:
            return "Initiate"
        elif xp >= 200:
            return "Novice"
        else:
            return "Applicant"
    else:
        # Level 0 (Primer)
        if xp >= 400:
            return "Initiate"
        elif xp >= 150:
            return "Novice"
        else:
            return "Applicant"


def get_rank_legacy(xp):
    """Legacy rank system based purely on XP (for backward compatibility)."""
    if xp >= 50000:
        return "Pro Hunter"
    elif xp >= 20000:
        return "Hunter"
    elif xp >= 5000:
        return "Examinee"
    elif xp >= 1000:
        return "Rookie"
    else:
        return "Applicant"


def get_achievements(lang, progress=None):
    progress = progress if progress is not None else load_progress()
    lang_progress = progress.get(lang, {})
    achievements = []

    total_xp = get_total_xp(lang, progress)
    current_streak, longest_streak = get_streak(lang, progress)

    if "1" in lang_progress:
        achievements.append({"id": "first_blood", "name": "First Blood", "desc": "Passed your first trial"})

    all_progress = load_progress()
    if all(k in all_progress.get(l, {}) for l in ["python", "c", "java"] for k in ["1"]):
        achievements.append({"id": "polyglot", "name": "Polyglot", "desc": "Passed Trial 1 in Python, C, and Java"})

    for trial_data in lang_progress.values():
        if isinstance(trial_data, dict) and trial_data.get("first_try") and trial_data.get("attempts", 0) == 1:
            achievements.append({"id": "speedrunner", "name": "Speedrunner", "desc": "Passed a trial on the first attempt"})
            break

    for trial_data in lang_progress.values():
        if isinstance(trial_data, dict) and trial_data.get("attempts", 0) >= 10:
            achievements.append({"id": "persistence", "name": "Persistence", "desc": "Made 10+ attempts on a single trial"})
            break

    if current_streak >= 7:
        achievements.append({"id": "week_warrior", "name": "Week Warrior", "desc": "7-day coding streak"})
    if current_streak >= 30:
        achievements.append({"id": "month_master", "name": "Month Master", "desc": "30-day coding streak"})
    if longest_streak >= 7:
        achievements.append({"id": "streak_starter", "name": "Streak Starter", "desc": "Achieved a 7-day streak (all-time)"})

    completed_levels = set()
    for lvl_num in sorted(LEVELS):
        if is_level_complete(lang, lvl_num, progress):
            completed_levels.add(lvl_num)

    if 5 in completed_levels:
        achievements.append({"id": "loop_master", "name": "Loop Master", "desc": "Completed Level 5: Loops"})
    if 10 in completed_levels:
        achievements.append({"id": "capstone_champion", "name": "Capstone Champion", "desc": "Completed Level 10: Capstone"})
    if len(completed_levels) == max(LEVELS):
        achievements.append({"id": "grandmaster", "name": "Grandmaster", "desc": "Completed all levels"})

    if total_xp >= 1000:
        achievements.append({"id": "xp_1k", "name": "Rising Star", "desc": "Earned 1,000 XP"})
    if total_xp >= 5000:
        achievements.append({"id": "xp_5k", "name": "Veteran", "desc": "Earned 5,000 XP"})
    if total_xp >= 20000:
        achievements.append({"id": "xp_20k", "name": "Elite", "desc": "Earned 20,000 XP"})

    return achievements


def show_progress(user_id: int | None = None):
    if user_id is not None:
        show_progress_db(user_id)
        return

    progress = load_progress()
    total = len(TRIALS)

    # Get Level 0 trial numbers
    level0_trials = LEVELS.get(0, {}).get("trials", [])
    level0_total = len(level0_trials)

    print("=== Progress ===\n")
    for lang in ["python", "c", "java"]:
        lang_progress = progress.get(lang, {})
        passed = len([k for k in lang_progress if k != "_streak"])
        bar_len = 20
        filled = int(bar_len * passed / total) if total else 0
        bar = "#" * filled + "-" * (bar_len - filled)
        pct = int(100 * passed / total) if total else 0

        xp = get_total_xp(lang, progress)
        rank = get_rank(xp)
        current_streak, longest_streak = get_streak(lang, progress)

        # Show Level 0 primer progress if not complete
        if level0_total > 0:
            level0_passed = sum(1 for t in level0_trials if lang_progress.get(str(t), {}).get("passed") or lang_progress.get(t, {}).get("passed"))
            if level0_passed < level0_total:
                primer_bar_len = 15
                primer_filled = int(primer_bar_len * level0_passed / level0_total) if level0_total else 0
                primer_bar = "▓" * primer_filled + "░" * (primer_bar_len - primer_filled)
                print(f"{lang:8s} Primer: [{primer_bar}] {level0_passed}/{level0_total}  (Level 0)")

        print(f"{lang:8s} [{bar}] {passed}/{total}  ({pct}%)  XP: {xp}  Rank: {rank}  Streak: {current_streak} (best: {longest_streak})")
    print()


# ---------- notes ----------


def save_notes(notes):
    path = _notes_file()
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(notes, f, indent=2)
    os.replace(tmp_path, path)


def add_note(text, user_id: int | None = None):
    if user_id is not None:
        # For database, we need a title - use first 50 chars of text as title
        return add_note_db(user_id, text[:50], text)

    text = text.strip()
    if not text:
        return None
    with _locked() as acquired:
        if not acquired:
            return None
        notes = load_notes()
        next_id = max([n["id"] for n in notes], default=0) + 1
        note = {
            "id": next_id,
            "text": text,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        notes.append(note)
        save_notes(notes)
        return note


def delete_note(note_id, user_id: int | None = None):
    if user_id is not None:
        return delete_note_db(user_id, note_id)

    with _locked() as acquired:
        if not acquired:
            return False
        notes = load_notes()
        remaining = [n for n in notes if n["id"] != note_id]
        removed = len(remaining) != len(notes)
        if removed:
            save_notes(remaining)
        return removed


# ---------- database-aware notes ----------

def load_notes(user_id: int | None = None):
    """Load notes - from database if user_id provided, otherwise from file."""
    if user_id is not None:
        return repos.get_notes(user_id)

    path = _notes_file()
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return []
    return []


def add_note_db(user_id: int, title: str, content: str) -> dict | None:
    """Add a note to database."""
    return repos.add_note(user_id, title, content)


def delete_note_db(user_id: int, note_id: int) -> bool:
    """Delete a note from database."""
    return repos.delete_note(user_id, note_id)


# ---------- database-aware overview ----------

def get_overview_db(user_id: int) -> dict:
    """Get overview from database for a user."""
    if user_id is None:
        return get_overview()

    total_trials = len(TRIALS)
    # Fetch progress once per language to avoid repeated DB calls
    progress_by_lang = {}
    for lang in ["python", "c", "java"]:
        progress_by_lang[lang] = repos.get_trial_progress(user_id, lang)

    per_language = {}
    for lang in ["python", "c", "java"]:
        progress = progress_by_lang[lang]
        passed_count = len([k for k, v in progress.items() if v.get("passed")])
        per_language[lang] = {
            "passed_count": passed_count,
            "total_trials": total_trials,
            "current_level": current_level(lang, user_id=user_id),
            "max_level": max(LEVELS),
        }
    return {
        "per_language": per_language,
        "levels": [
            {
                "level": n,
                "name": lvl["name"],
                "trials": lvl["trials"],
                "complete": {
                    "python": all(t in progress_by_lang["python"] and progress_by_lang["python"].get(t, {}).get("passed") for t in lvl["trials"]),
                    "c": all(t in progress_by_lang["c"] and progress_by_lang["c"].get(t, {}).get("passed") for t in lvl["trials"]),
                    "java": all(t in progress_by_lang["java"] and progress_by_lang["java"].get(t, {}).get("passed") for t in lvl["trials"]),
                },
            }
            for n, lvl in sorted(LEVELS.items())
        ],
    }


# ---------- overview ----------

def get_overview(user_id: int | None = None):
    if user_id is not None:
        return get_overview_db(user_id)

    progress = load_progress()
    total_trials = len(TRIALS)
    per_language = {}
    for lang in ["python", "c", "java"]:
        passed = progress.get(lang, {})
        per_language[lang] = {
            "passed_count": len([k for k in passed if k != "_streak"]),
            "total_trials": total_trials,
            "current_level": current_level(lang, progress),
            "max_level": max(LEVELS),
        }
    return {
        "per_language": per_language,
        "levels": [
            {
                "level": n,
                "name": lvl["name"],
                "trials": lvl["trials"],
                "complete": {
                    "python": all(str(t) in progress.get("python", {}) and progress["python"][str(t)].get("passed_at") for t in lvl["trials"]),
                    "c": all(str(t) in progress.get("c", {}) and progress["c"][str(t)].get("passed_at") for t in lvl["trials"]),
                    "java": all(str(t) in progress.get("java", {}) and progress["java"][str(t)].get("passed_at") for t in lvl["trials"]),
                },
            }
            for n, lvl in sorted(LEVELS.items())
        ],
    }


# ---------- setup check ----------

def check_setup():
    print("=== Checking your setup ===\n")

    py = sys.executable or shutil.which("python") or shutil.which("python3")
    print(f"[{'OK ' if py else 'MISSING'}] Python interpreter: {py or 'not found'}")

    gcc = shutil.which("gcc")
    print(f"[{'OK ' if gcc else 'MISSING'}] C compiler (gcc): {gcc or 'not found'}")

    javac = shutil.which("javac")
    java = shutil.which("java")
    java_ok = bool(javac and java)
    print(f"[{'OK ' if java_ok else 'MISSING'}] Java (javac + java): {'found' if java_ok else 'not found'}")

    print()
    if not gcc:
        print("-> To get gcc on Windows: install MinGW-w64 (https://winlibs.com) or MSYS2, then add its bin folder to your PATH.")
    if not java_ok:
        print("-> To get Java on Windows: install a JDK, e.g. Eclipse Temurin (https://adoptium.net), then open a NEW terminal and check `javac -version`.")
    if not py:
        print("-> To get Python on Windows: install from https://python.org and tick 'Add python.exe to PATH' during setup.")
    print()

    return {"python": bool(py), "c": bool(gcc), "java": java_ok}


# ---------- running trials ----------

def run_with_timeout(cmd, timeout, phase, stdin_text=""):
    try:
        return subprocess.run(
            cmd, check=False, input=stdin_text, capture_output=True, text=True, timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return None


TIMEOUT_MESSAGES = {
    "compile": "Compiling took too long. That's the build itself being slow, not a bug in your code -- try running the trial again.",
    "run": "Your program took too long to run (possible infinite loop). Trial failed -- check for a loop that never ends.",
}


def check_uses_function_python(source_code):
    try:
        tree = ast.parse(source_code)
    except SyntaxError:
        return False
    defined = {node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)}
    if not defined:
        return False
    called = {
        node.func.id for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    }
    return bool(defined & called)


def _tree_sitter_check_c(source_code):
    lang = _get_c_language()
    if lang is None:
        return None

    parser = Parser(lang)
    tree = parser.parse(source_code.encode("utf-8"))
    root = tree.root_node

    defined = set()
    called = set()

    def walk(node):
        if node.type == "function_definition":
            for child in node.children:
                if child.type == "function_declarator":
                    for grandchild in child.children:
                        if grandchild.type == "identifier":
                            name = source_code[grandchild.start_byte:grandchild.end_byte]
                            if name != "main":
                                defined.add(name)
                            break
        elif node.type == "call_expression":
            for child in node.children:
                if child.type == "identifier":
                    name = source_code[child.start_byte:child.end_byte]
                    called.add(name)
                    break

        for child in node.children:
            walk(child)

    walk(root)
    return bool(defined & called)


_C_TYPE_KEYWORDS = r"(?:int|void|float|double|char|long|short|unsigned)"
_C_FUNC_DEF_RE = re.compile(
    r"(?:^|(?<=[{};]))\s*(?:" + _C_TYPE_KEYWORDS + r"\s+)+\**\s*(\w+)\s*\([^;{}]*\)\s*\{",
    re.MULTILINE,
)

_JAVA_MOD = r"(?:public|private|protected|static|final)"
_JAVA_TYPE = r"(?:int|void|double|float|long|boolean|char|String)"
_JAVA_METHOD_DEF_RE = re.compile(
    r"(?:^|(?<=[{};]))\s*(?:" + _JAVA_MOD + r"\s+)*(?:" + _JAVA_TYPE + r")\s*(?:\[\])?\s+(\w+)\s*\([^;{}]*\)\s*\{",
    re.MULTILINE,
)


def check_uses_function_c(source_code):
    if TREE_SITTER_AVAILABLE:
        result = _tree_sitter_check_c(source_code)
        if result is not None:
            return result
    names = _C_FUNC_DEF_RE.findall(source_code)
    return bool([n for n in names if n != "main"])


def _tree_sitter_check_java(source_code):
    lang = _get_java_language()
    if lang is None:
        return None

    parser = Parser(lang)
    tree = parser.parse(source_code.encode("utf-8"))
    root = tree.root_node

    defined = set()
    called = set()

    def walk(node):
        if node.type == "method_declaration":
            for child in node.children:
                if child.type == "identifier":
                    name = source_code[child.start_byte:child.end_byte]
                    if name != "main":
                        defined.add(name)
                    break
        elif node.type == "method_invocation":
            for child in node.children:
                if child.type == "identifier":
                    name = source_code[child.start_byte:child.end_byte]
                    called.add(name)
                    break
                elif child.type == "field_access":
                    for grandchild in child.children:
                        if grandchild.type == "identifier":
                            name = source_code[grandchild.start_byte:grandchild.end_byte]
                            called.add(name)
                            break
                    break

        for child in node.children:
            walk(child)

    walk(root)
    return bool(defined & called)


def check_uses_function_java(source_code):
    if TREE_SITTER_AVAILABLE:
        result = _tree_sitter_check_java(source_code)
        if result is not None:
            return result
    names = _JAVA_METHOD_DEF_RE.findall(source_code)
    return bool([n for n in names if n != "main"])


FUNCTION_CHECKERS = {
    "python": check_uses_function_python,
    "c": check_uses_function_c,
    "java": check_uses_function_java,
}


def build_run_command(lang, trial_num, solution_path, tmp):
    if lang == "python":
        interpreter = sys.executable or shutil.which("python") or shutil.which("python3")
        if not interpreter:
            return None, "No Python interpreter found. Run --check-setup for help."
        return [interpreter, solution_path], None

    if lang == "c":
        gcc = shutil.which("gcc")
        if not gcc:
            return None, "No C compiler found. Run --check-setup for help."
        exe_path = os.path.join(tmp, "trial_exe")
        compile_result = run_with_timeout([gcc, solution_path, "-o", exe_path], 15, "compile")
        if compile_result is None:
            return None, TIMEOUT_MESSAGES["compile"]
        if compile_result.returncode != 0:
            return None, (
                "--- Compile error ---\n" + compile_result.stderr +
                "\n>> The examiner can't even read your form. Fix the error above and try again."
            )
        return [exe_path], None

    if lang == "java":
        javac = shutil.which("javac")
        java = shutil.which("java")
        if not (javac and java):
            return None, "No Java toolchain found. Run --check-setup for help."
        class_name = java_class_name(trial_num)
        dest_file = os.path.join(tmp, f"{class_name}.java")
        # os.path.samefile() raises FileNotFoundError if dest doesn't exist yet
        try:
            if not os.path.samefile(solution_path, dest_file):
                shutil.copy(solution_path, dest_file)
        except OSError:
            # dest_file doesn't exist or other OS error - just copy
            shutil.copy(solution_path, dest_file)
        compile_result = run_with_timeout([javac, dest_file], 25, "compile")
        if compile_result is None:
            return None, TIMEOUT_MESSAGES["compile"]
        if compile_result.returncode != 0:
            return None, (
                "--- Compile error ---\n" + compile_result.stderr +
                "\n>> The examiner can't even read your form. Fix the error above and try again."
            )
        return [java, "-cp", tmp, class_name], None

    return None, f"Unknown language: {lang}"


def diagnose_mismatch(expected, actual):
    if expected == actual:
        return None
    if expected.lower() == actual.lower():
        return "Looks like a capitalization difference."
    if expected.replace(" ", "") == actual.replace(" ", ""):
        return "Looks like a spacing difference -- check for a missing or extra space."
    return None


def run_trial_structured(lang, trial_num, solution_path, user_id: int | None = None):
    trial = TRIALS.get(trial_num)
    if not trial:
        return {"ok": False, "error": f"Unknown trial {trial_num}"}

    if not is_unlocked(lang, trial_num, user_id=user_id):
        prev = previous_trial_in_sequence(trial_num)
        detail = f"pass Trial {prev} in {lang} first" if prev is not None else "it isn't available yet"
        return {"ok": False, "locked": True, "error": f"Trial {trial_num} is locked -- {detail}."}

    if not os.path.exists(solution_path):
        return {"ok": False, "error": f"Solution file not found: {solution_path}"}

    with open(solution_path, encoding="utf-8") as f:
        source = f.read()

    requires_fn = trial.get("requires_function", False)
    if requires_fn:
        checker = FUNCTION_CHECKERS.get(lang)
        if checker and not checker(source):
            return {
                "ok": False,
                "error": f"Trial {trial_num} requires defining and calling a function.",
                "hint": get_validation_hint(lang, trial_num) or "Define a function and call it.",
            }

    with tempfile.TemporaryDirectory() as tmp:
        run_cmd, err = build_run_command(lang, trial_num, solution_path, tmp)
        if err:
            return {"ok": False, "error": err}

        all_passed = True
        results = []
        for case in trial["cases"]:
            stdin = case.get("stdin", "")
            expected = case["expected"]
            proc = run_with_timeout(run_cmd, 10, "run", stdin)
            if proc is None:
                return {"ok": False, "error": TIMEOUT_MESSAGES["run"]}
            actual = proc.stdout.rstrip("\n")
            passed = actual == expected
            all_passed = all_passed and passed
            hint = diagnose_mismatch(expected, actual) if not passed else None
            results.append({
                "passed": passed,
                "stdin": stdin,
                "expected": expected,
                "actual": actual,
                "hint": hint,
            })

    if all_passed:
        newly_passed, xp_awarded, leveled_up = mark_passed_db(user_id, lang, trial_num)
        record_attempt_db(user_id, lang, trial_num, passed=True)
        return {
            "ok": True,
            "passed": True,
            "newly_passed": newly_passed,
            "xp_awarded": xp_awarded,
            "leveled_up": leveled_up,
            "results": results,
        }
    else:
        record_attempt_db(user_id, lang, trial_num, passed=False)
        return {"ok": True, "passed": False, "results": results}


def list_trials():
    return [
        {
            "num": num,
            "title": data["title"],
            "narrative": data["narrative"],
            "case_count": len(data["cases"]),
            "trial_type": data.get("trial_type", "unknown"),
        }
        for num, data in sorted(TRIALS.items())
    ]


# ---------- CLI entry point ----------

def main():
    parser = argparse.ArgumentParser(description="HxH Coding Trials")
    parser.add_argument("--check-setup", action="store_true")
    parser.add_argument("--progress", action="store_true")
    parser.add_argument("--overview", action="store_true")
    parser.add_argument("--lang", choices=["python", "c", "java"])
    parser.add_argument("--trial", type=int)
    parser.add_argument("--list-trials", action="store_true")
    parser.add_argument("--list-levels", action="store_true")
    args = parser.parse_args()

    if args.check_setup:
        check_setup()
        return

    if args.progress:
        show_progress()
        return

    if args.overview:
        print(json.dumps(get_overview(), indent=2))
        return

    if args.list_trials:
        for t in list_trials():
            print(f"  {t['num']:3d}: {t['title']} ({t['case_count']} cases) [{t['trial_type']}]")
        return

    if args.list_levels:
        for num, lvl in sorted(LEVELS.items()):
            trials_str = ", ".join(str(t) for t in lvl["trials"])
            print(f"  Level {num}: {lvl['name']}  [trials: {trials_str}]")
        return

    if args.lang and args.trial:
        path = solution_path_for(args.lang, args.trial)
        result = run_trial_structured(args.lang, args.trial, path)
        print(json.dumps(result, indent=2))
        return

    parser.print_help()


if __name__ == "__main__":
    main()