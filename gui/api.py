"""
GUI backend API.

pywebview exposes every public method on an instance of this class to the
page's JavaScript as `pywebview.api.<method_name>(...)`, returning a Promise.
This file deliberately contains no UI code -- it just adapts the engine package's
already-tested engine for that calling convention.
"""

import os
import sys

# Make the parent folder (where engine package lives) importable regardless of
# what directory the GUI is launched from.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine import auth
from engine import repositories as repos
from engine.core import (
    LEVELS,
    TRIALS,
    add_note,
    check_setup,
    current_level,
    delete_note,
    get_overview,
    get_validation_hint,
    is_unlocked,
    load_notes,
    load_progress,
    ordered_trial_sequence,
    previous_trial_in_sequence,
    run_trial_structured,
    solution_path_for,
)
from engine.projects import (
    get_project,
    get_project_status,
    list_projects,
    load_project_progress,
    start_project,
    submit_project,
)


class Api:
    def check_setup(self):
        """Returns which toolchains are available, e.g.
        {"python": true, "c": true, "java": false}"""
        return check_setup()

    def list_trials(self):
        """Returns metadata for every trial (title, narrative, case count)."""
        trials_list = []
        for trial_num in ordered_trial_sequence():
            trial = TRIALS.get(trial_num, {})
            trials_list.append({
                "num": trial_num,  # Changed from trial_num to match TypeScript Trial interface
                "title": trial.get("title", f"Trial {trial_num}"),
                "narrative": trial.get("narrative", ""),
                "case_count": len(trial.get("cases", [])),
                "trial_type": trial.get("trial_type", "unknown"),
                "requires_function": trial.get("requires_function", False),
            })
        return trials_list

    def get_progress(self):
        """Returns {"python": {"1": {...}, "3": {...}}, "c": {...}, "java": {...}}
        plus a computed summary per language."""
        raw = load_progress()
        level0_trials = LEVELS.get(0, {}).get("trials", [])
        level0_total = len(level0_trials)
        summary = {}
        for lang in ["python", "c", "java"]:
            lang_raw = raw.get(lang, {})
            # Only count trials that are actually passed (have passed_at or passed=true)
            passed = [n for n in lang_raw if n.isdigit() and lang_raw[n].get("passed", False)]
            passed_count = len(passed)

            # Level 0 primer progress - check passed status, not just key existence
            level0_passed = sum(1 for t in level0_trials if lang_raw.get(str(t), {}).get("passed") or lang_raw.get(t, {}).get("passed"))

            summary[lang] = {
                "passed_trials": [int(n) for n in passed],
                "passed_count": passed_count,
                "total": len(TRIALS),
                "primer": {
                    "passed": level0_passed,
                    "total": level0_total,
                    "complete": level0_passed >= level0_total,
                } if level0_total > 0 else None,
            }
        return summary

    def get_solution(self, lang, trial_num):
        """Returns the current contents of the solution file for this
        language/trial (so the editor can be pre-filled with whatever was
        last saved, including a blank starter on first load), the lesson
        text for this language, and whether this trial is currently locked."""
        trial_num = int(trial_num)
        path = solution_path_for(lang, trial_num)
        trial = TRIALS.get(trial_num, {})
        lesson = trial.get("lesson", {}).get(lang)
        locked = not is_unlocked(lang, trial_num)
        if not os.path.exists(path):
            return {"ok": False, "error": f"No starter file found at {path}",
                     "lesson": lesson, "locked": locked}
        with open(path, "r", encoding="utf-8") as f:
            return {"ok": True, "code": f.read(), "lesson": lesson, "locked": locked}

    def save_and_run(self, lang, trial_num, code):
        """Writes the given code to the trial's solution file, then runs it
        through the same checker used by the CLI. Returns the structured
        result dict from engine.run_trial_structured(). Checks the lock
        before touching the file at all -- a locked trial's file is never
        overwritten just because Run was clicked. The prerequisite trial
        comes from engine.previous_trial_in_sequence(), never
        trial_num - 1 -- trial numbers aren't always inserted in play
        order (see engine.ordered_trial_sequence() for why)."""
        trial_num = int(trial_num)
        if not is_unlocked(lang, trial_num):
            prev_trial = previous_trial_in_sequence(trial_num)
            detail = (f"pass Trial {prev_trial} in {lang} first" if prev_trial
                      is not None else "it isn't available yet")
            return {
                "ok": False, "locked": True,
                "error": f"Trial {trial_num} is locked -- {detail}.",
            }
        path = solution_path_for(lang, trial_num)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(code)
        result = run_trial_structured(lang, trial_num, path)
        # Transform result to match frontend expectations (expected, stdout, hint at top level)
        if result.get("ok") and "results" in result and result["results"]:
            first_result = result["results"][0]
            # Promote fields from first test case to top level for frontend compatibility
            result = {**result, "expected": first_result.get("expected", ""),
                      "stdout": first_result.get("actual", ""),
                      "hint": first_result.get("hint", "")}
        return result

    def get_levels(self):
        """Returns level metadata as a list (each item carries its own
        level number, rather than keying an object by it, since JSON
        object keys are always strings and that's an easy place for a
        subtle int/string bug to creep in)."""
        return [
            {"level": num, "name": lvl["name"], "trials": lvl["trials"]}
            for num, lvl in sorted(LEVELS.items())
        ]

    def get_overview(self):
        """Stats for an About/progress view: level and pass count per
        language, plus the full level roadmap."""
        return get_overview()

    def get_welcome(self):
        """Returns welcome message for new users (total passed == 0)."""
        overview = get_overview()
        total_passed = sum(info['passed_count'] for info in overview["per_language"].values())

        if total_passed == 0:
            return {
                "show_welcome": True,
                "message": """Welcome to the Hunter Exam!

You're about to begin your journey. But first — the basics.

**LEVEL 0: Heavens Arena — Floor 0 (The Primer)**
  Trial 100: License Photo     →  print / printf / println
  Trial 101: Nen Type          →  variables & assignment
  Trial 102: First Applicant   →  reading input
  Trial 103: First Error       →  reading error messages
  Trial 104: Hunter Notes      →  writing comments

These 5 trials teach the absolute fundamentals in Python, C, and Java.
Complete them to unlock Level 1 (Trial 1: Roll Call).

**Your first step:** Select a language and start Trial 100.

Each trial includes a beginner-friendly lesson explaining the concept,
syntax, common mistakes, and WHY it matters. Progress is sequential —
pass Trial 100 to unlock 101, and so on.""",
                "primer_trials": [100, 101, 102, 103, 104],
                "next_unlock": 1
            }
        return {"show_welcome": False}

    def list_notes(self):
        return load_notes()

    def add_note(self, text):
        note = add_note(text)
        return {"ok": note is not None, "note": note}

    def delete_note(self, note_id):
        return {"ok": delete_note(int(note_id))}

    def get_validation_hint(self, lang, trial_num):
        """Returns a language-specific validation hint for the trial type."""
        trial_num = int(trial_num)
        hint = get_validation_hint(lang, trial_num)
        return {"ok": True, "hint": hint}

    # --- Project/Capstone methods ---

    def list_projects(self):
        """List all capstone projects with status for all languages."""
        projects = list_projects()

        result = {}
        for lang in ["python", "c", "java"]:
            result[lang] = []
            for p in projects:
                status = get_project_status(lang, p["project_id"])
                result[lang].append({**p, **status})
        return result

    def start_project(self, lang, project_id):
        """Start a capstone project."""
        return start_project(lang, project_id)

    def get_project_files(self, lang, project_id):
        """Get current files in project working directory."""
        proj_progress = load_project_progress()
        key = f"{lang}:{project_id}"
        pp = proj_progress.get(key)

        if not pp or not pp.working_dir or not os.path.exists(pp.working_dir):
            return {"ok": False, "error": "Project not started"}

        files = {}
        for root, dirs, filenames in os.walk(pp.working_dir):
            for fname in filenames:
                fpath = os.path.join(root, fname)
                rel = os.path.relpath(fpath, pp.working_dir)
                with open(fpath, "r", encoding="utf-8") as f:
                    files[rel] = f.read()
        return {"ok": True, "files": files, "working_dir": pp.working_dir}

    def save_project_files(self, lang, project_id, files):
        """Save files to project working directory."""
        proj_progress = load_project_progress()
        key = f"{lang}:{project_id}"
        pp = proj_progress.get(key)

        if not pp or not pp.working_dir:
            return {"ok": False, "error": "Project not started"}

        for rel_path, content in files.items():
            fpath = os.path.join(pp.working_dir, rel_path)
            os.makedirs(os.path.dirname(fpath), exist_ok=True)
            with open(fpath, "w", encoding="utf-8") as f:
                f.write(content)
        return {"ok": True}

    def submit_project(self, lang, project_id, files):
        """Submit project for grading."""
        return submit_project(lang, project_id, files)

    def get_submission_history(self, lang, project_id):
        """Get submission history with feedback."""
        proj_progress = load_project_progress()
        key = f"{lang}:{project_id}"
        pp = proj_progress.get(key)

        if not pp:
            return {"ok": False, "error": "Project not started"}

        project = get_project(project_id)
        max_attempts = project.max_attempts if project else 4

        return {
            "ok": True,
            "attempts": [{"attempt": a.attempt, "passed": a.passed, "score": a.score,
                          "test_results": a.test_results, "hints_revealed": a.hints_revealed,
                          "feedback": a.feedback, "submitted_at": a.submitted_at}
                         for a in pp.attempts],
            "current_attempt": pp.current_attempt,
            "max_attempts": max_attempts,
        }

    # --- Authentication methods ---

    def register(self, username, password):
        """Register a new user."""
        result = auth.register_user(username, password)
        return result

    def login(self, username, password):
        """Login a user."""
        result = auth.login_user(username, password)
        if result["ok"]:
            # Return token for frontend to store
            return {"ok": True, "token": result["token"], "user_id": result["user_id"], "username": result["username"], "message": result["message"]}
        return result

    def logout(self):
        """Logout current user."""
        result = auth.logout_user()
        return result

    def validate_session(self, token):
        """Validate a session token and return user info if valid."""
        user_id = auth.validate_session_token(token)
        if user_id:
            user = auth.get_user_profile(user_id)
            if user:
                return {"ok": True, "user_id": user_id, "username": user["username"], "xp": user["xp"], "rank": user["rank"]}
        return {"ok": False, "error": "Invalid or expired session"}

    def get_current_user(self, token):
        """Get current user from token (alias for validate_session)."""
        return self.validate_session(token)

    def get_user_profile(self, token):
        """Get detailed user profile."""
        user_id = auth.validate_session_token(token)
        if user_id:
            user = auth.get_user_profile(user_id)
            if user:
                return {"ok": True, "user": user}
        return {"ok": False, "error": "Invalid or expired session"}

    # --- Database-aware methods (require token) ---

    def get_progress_db(self, token):
        """Get progress for authenticated user."""
        user_id = auth.validate_session_token(token)
        if not user_id:
            return {"ok": False, "error": "Not authenticated"}

        level0_trials = LEVELS.get(0, {}).get("trials", [])
        level0_total = len(level0_trials)
        summary = {}
        for lang in ["python", "c", "java"]:
            progress = repos.get_trial_progress(user_id, lang)
            passed = [k for k, v in progress.items() if v.get("passed")]
            passed_count = len(passed)

            # Level 0 primer progress
            level0_passed = sum(1 for t in level0_trials if t in passed or str(t) in passed)

            summary[lang] = {
                "passed_trials": [int(n) for n in passed],
                "passed_count": passed_count,
                "total": len(TRIALS),
                "primer": {
                    "passed": level0_passed,
                    "total": level0_total,
                    "complete": level0_passed >= level0_total,
                } if level0_total > 0 else None,
            }
        return {"ok": True, "data": {"ok": True, "progress": summary}}

    def get_overview_db(self, token):
        """Get overview for authenticated user."""
        user_id = auth.validate_session_token(token)
        if not user_id:
            return {"ok": False, "error": "Not authenticated"}

        return {"ok": True, "data": {"ok": True, "overview": get_overview(user_id)}}

    def get_achievements_db(self, token, lang):
        """Get achievements for authenticated user."""
        user_id = auth.validate_session_token(token)
        if not user_id:
            return {"ok": False, "error": "Not authenticated"}

        from engine.core import get_achievements_db, get_rank_db, get_streak_db, get_total_xp_db
        achievements = get_achievements_db(user_id, lang)
        xp = get_total_xp_db(user_id, lang)
        rank = get_rank_db(user_id)
        current_streak, longest_streak = get_streak_db(user_id)

        return {
            "ok": True,
            "data": {
                "ok": True,
                "achievements": achievements,
                "xp": xp,
                "rank": rank,
                "current_streak": current_streak,
                "longest_streak": longest_streak,
            }
        }

    def get_notes_db(self, token):
        """Get notes for authenticated user."""
        user_id = auth.validate_session_token(token)
        if not user_id:
            return {"ok": False, "error": "Not authenticated"}

        notes = repos.get_notes(user_id)
        return {"ok": True, "data": {"ok": True, "notes": notes}}

    def add_note_db(self, token, title, content):
        """Add note for authenticated user."""
        user_id = auth.validate_session_token(token)
        if not user_id:
            return {"ok": False, "error": "Not authenticated"}

        note = repos.add_note(user_id, title, content)
        return {"ok": note is not None, "data": {"ok": note is not None, "note": note}}

    def delete_note_db(self, token, note_id):
        """Delete note for authenticated user."""
        user_id = auth.validate_session_token(token)
        if not user_id:
            return {"ok": False, "error": "Not authenticated"}

        result = repos.delete_note(user_id, note_id)
        return {"ok": result, "data": {"ok": result}}

    def run_trial_structured_db(self, token, lang, trial_num, code):
        """Run trial for authenticated user."""
        user_id = auth.validate_session_token(token)
        if not user_id:
            return {"ok": False, "error": "Not authenticated"}

        trial_num = int(trial_num)
        path = solution_path_for(lang, trial_num)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(code)

        from engine.core import run_trial_structured
        result = run_trial_structured(lang, trial_num, path, user_id=user_id)
        # Transform result to match frontend expectations (expected, stdout, hint at top level)
        if result.get("ok") and "results" in result and result["results"]:
            first_result = result["results"][0]
            # Promote fields from first test case to top level for frontend compatibility
            result = {**result, "expected": first_result.get("expected", ""),
                      "stdout": first_result.get("actual", ""),
                      "hint": first_result.get("hint", "")}
        # Wrap in double-wrapped format for consistency
        return {"ok": True, "data": {"ok": True, **result}}

    def get_solution_db(self, token, lang, trial_num):
        """Get solution for authenticated user."""
        user_id = auth.validate_session_token(token)
        if not user_id:
            return {"ok": False, "error": "Not authenticated"}

        trial_num = int(trial_num)
        path = solution_path_for(lang, trial_num)
        trial = TRIALS.get(trial_num, {})
        lesson = trial.get("lesson", {}).get(lang)
        locked = not is_unlocked(lang, trial_num, user_id=user_id)
        if not os.path.exists(path):
            return {"ok": False, "error": f"No starter file found at {path}",
                     "lesson": lesson, "locked": locked}
        with open(path, "r", encoding="utf-8") as f:
            return {"ok": True, "data": {"ok": True, "code": f.read(), "lesson": lesson, "locked": locked}}

    def list_projects_db(self, token):
        """List projects for authenticated user."""
        user_id = auth.validate_session_token(token)
        if not user_id:
            return {"ok": False, "error": "Not authenticated"}

        from engine import repositories as repos

        projects = list_projects()
        project_progress = repos.get_project_progress_all(user_id)

        result = {}
        for lang in ["python", "c", "java"]:
            curr_level = current_level(lang, user_id=user_id)
            result[lang] = []
            lang_progress = project_progress.get(lang, {})
            for p in projects:
                unlocked = curr_level >= p["required_level"]
                reason = f"Complete Level {p['required_level']} first (currently at Level {curr_level})" if not unlocked else ""
                pp = lang_progress.get(p["project_id"])
                if pp:
                    status = {
                        "project_id": p["project_id"],
                        "status": pp["status"],
                        "locked": not unlocked,
                        "lock_reason": reason,
                        "attempts_used": pp["current_attempt"],
                        "max_attempts": p["max_attempts"],
                        "started_at": pp["started_at"],
                        "working_dir": pp["working_dir"],
                    }
                else:
                    status = {
                        "ok": True,
                        "project_id": p["project_id"],
                        "status": "locked" if not unlocked else "available",
                        "locked": not unlocked,
                        "lock_reason": reason,
                        "attempts_used": 0,
                        "max_attempts": p["max_attempts"],
                    }
                result[lang].append({**p, **status})
        return {"ok": True, "data": {"ok": True, "projects": result}}

    def start_project_db(self, token, lang, project_id):
        """Start a capstone project for authenticated user."""
        user_id = auth.validate_session_token(token)
        if not user_id:
            return {"ok": False, "error": "Not authenticated"}

        from engine.projects import get_project, start_project

        project = get_project(project_id)
        if not project:
            return {"ok": False, "error": "Project not found"}

        # Check if unlocked using DB-aware current_level
        curr_level = current_level(lang, user_id=user_id)
        if curr_level < project.required_level:
            return {"ok": False, "error": f"Complete Level {project.required_level} first (currently at Level {curr_level})", "locked": True}

        # Use file-based start_project to create working directory, but record in DB
        file_result = start_project(lang, project_id)
        if not file_result.get("ok"):
            return file_result

        # Record in database
        from engine import repositories as repos
        repos.start_project_progress(user_id, lang, project_id, project.max_attempts, file_result["working_dir"])

        return file_result

    def get_project_files_db(self, token, lang, project_id):
        """Get current files in project working directory for authenticated user."""
        user_id = auth.validate_session_token(token)
        if not user_id:
            return {"ok": False, "error": "Not authenticated"}

        # Use existing file-based method (working dir is shared, files are per-user via DB)
        return self.get_project_files(lang, project_id)

    def save_project_files_db(self, token, lang, project_id, files):
        """Save files to project working directory for authenticated user."""
        user_id = auth.validate_session_token(token)
        if not user_id:
            return {"ok": False, "error": "Not authenticated"}

        # Use existing file-based method
        return self.save_project_files(lang, project_id, files)

    def submit_project_db(self, token, lang, project_id, files):
        """Submit project for grading for authenticated user."""
        user_id = auth.validate_session_token(token)
        if not user_id:
            return {"ok": False, "error": "Not authenticated"}

        from engine.projects import submit_project

        # Use file-based submit_project which handles grading, but ensure DB is updated
        result = submit_project(lang, project_id, files)
        if result.get("ok"):
            # DB is updated within submit_project via repositories
            pass
        return result

    def get_submission_history_db(self, token, lang, project_id):
        """Get submission history with feedback for authenticated user."""
        user_id = auth.validate_session_token(token)
        if not user_id:
            return {"ok": False, "error": "Not authenticated"}

        from engine import repositories as repos

        submissions = repos.get_submissions(user_id, project_id, lang)
        project = get_project(project_id)
        max_attempts = project.max_attempts if project else 4

        return {
            "ok": True,
            "attempts": submissions,
            "current_attempt": len(submissions),
            "max_attempts": max_attempts,
        }