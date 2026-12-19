"""
HxH Coding Trials -- CLI Entry Point (v3)

This is a thin shim that delegates to the engine package.
Maintains full backward compatibility with the original checker.py interface.
"""

import argparse
import os
import sys

# Add engine to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from engine import auth
from engine.core import (
    LEVELS,
    TRIALS,
    add_note,
    build_run_command,
    check_setup,
    check_uses_function_c,
    check_uses_function_java,
    check_uses_function_python,
    current_level,
    delete_note,
    diagnose_mismatch,
    get_achievements,
    get_achievements_db,
    get_overview,
    get_rank,
    get_rank_db,
    get_streak,
    get_streak_db,
    get_total_xp,
    get_total_xp_db,
    get_validation_hint,
    is_level_complete,
    is_unlocked,
    java_class_name,
    level_for_trial,
    list_trials,
    load_notes,
    load_progress,
    mark_passed,
    mark_passed_db,
    ordered_trial_sequence,
    previous_trial_in_sequence,
    record_attempt,
    record_attempt_db,
    run_trial_structured,
    save_notes,
    save_progress,
    show_progress,
    show_progress_db,
    solution_path_for,
)
from engine.db import init_db
from engine.projects import (
    get_project,
    get_project_status,
    list_projects,
    start_project,
    submit_project,
)

# Checker-specific file paths (can be monkeypatched by tests)
PROGRESS_FILE = "progress.json"
NOTES_FILE = "notes.json"
LOCK_FILE = ".hxh_lock"

# Initialize database on import
init_db()


def get_current_user_id():
    """Get current user ID from CLI session."""
    return auth.get_current_user_id()

# Re-export for backward compatibility
__all__ = [
    "LEVELS",
    "LOCK_FILE",
    "NOTES_FILE",
    "PROGRESS_FILE",
    "TRIALS",
    "add_note",
    "build_run_command",
    "check_setup",
    "check_uses_function_c",
    "check_uses_function_java",
    "check_uses_function_python",
    "current_level",
    "delete_note",
    "diagnose_mismatch",
    "get_achievements",
    "get_achievements_db",
    "get_overview",
    "get_rank",
    "get_rank_db",
    "get_streak",
    "get_streak_db",
    "get_total_xp",
    "get_total_xp_db",
    "get_validation_hint",
    "is_level_complete",
    "is_unlocked",
    "java_class_name",
    "level_for_trial",
    "list_trials",
    "load_notes",
    "load_progress",
    "mark_passed",
    "mark_passed_db",
    "ordered_trial_sequence",
    "previous_trial_in_sequence",
    "record_attempt",
    "record_attempt_db",
    "run_trial_structured",
    "save_notes",
    "save_progress",
    "show_progress",
    "show_progress_db",
    "solution_path_for",
]


def print_welcome(user_id=None):
    """Print welcome message for new users introducing the Level 0 primer."""
    overview = get_overview(user_id)

    # Check if user is brand new (no trials passed in any language)
    total_passed = sum(info['passed_count'] for info in overview["per_language"].values())

    if total_passed == 0:
        print("""
╔═══════════════════════════════════════════════════════════════════╗
║                    WELCOME TO THE HUNTER EXAM                     ║
║                   HxH Coding Trials — Primer                      ║
╚═══════════════════════════════════════════════════════════════════╝

You're about to take the Hunter Exam. But first — the basics.

┌─────────────────────────────────────────────────────────────────┐
│  LEVEL 0: Heavens Arena — Floor 0 (The Primer)                 │
│  ─────────────────────────────────────────────────────────────  │
│  Trial 100: License Photo        →  print / printf / println   │
│  Trial 101: Nen Type             →  variables & assignment     │
│  Trial 102: First Applicant      →  reading input              │
│  Trial 103: First Error          →  reading error messages     │
│  Trial 104: Hunter Notes         →  writing comments           │
└─────────────────────────────────────────────────────────────────┘

These 5 trials teach the absolute fundamentals — the same concepts
in Python, C, and Java. Complete them to unlock Level 1.

🎯 YOUR FIRST STEP:
   Choose a language and run Trial 100:

   python checker.py --lang python --trial 100
   python checker.py --lang c --trial 100
   python checker.py --lang java --trial 100

📚 Each trial includes a beginner-friendly lesson explaining the
   concept, syntax, common mistakes, and WHY it matters.

🔓 Progress is sequential — pass Trial 100 to unlock 101, etc.
   Level 1 (Trial 1: Roll Call) unlocks after Trial 104.

Type 'python checker.py --progress' anytime to see your status.
""")
    else:
        # Show brief welcome back with current status
        print(f"Welcome back! You've passed {total_passed} trial(s) so far.")
        print_about(user_id)


def print_about(user_id=None):
    overview = get_overview(user_id)
    print("=== About / Your Progress ===\n")
    for lang in ["python", "c", "java"]:
        info = overview["per_language"][lang]
        print(f"{lang}: Level {info['current_level']}/{info['max_level']}, "
              f"{info['passed_count']}/{info['total_trials']} trials passed")
    print("\nLevels:")
    for lvl in overview["levels"]:
        trial_count = len(lvl.get("trials", []))
        status = f"{trial_count} trial(s)" if trial_count else "coming soon"
        print(f"  {lvl['level']:2d}. {lvl['name']} -- {status}")
    print()


def print_notes(user_id=None):
    notes = load_notes(user_id=user_id)
    if not notes:
        print("No notes yet. Add one with --add-note \"text\".")
        return
    print("=== Your Notes ===\n")
    for n in notes:
        text = n.get('content', n.get('text', ''))
        print(f"[{n['id']}] {text}")
    print()


def print_achievements(lang, user_id=None):
    """Print achievements for a language."""
    if user_id is not None:
        achievements = get_achievements_db(user_id, lang)
        xp = get_total_xp_db(user_id, lang)
        rank = get_rank_db(user_id)
        current_streak, longest_streak = get_streak_db(user_id)
    else:
        progress = load_progress()
        achievements = get_achievements(lang, progress)
        xp = get_total_xp(lang, progress)
        rank = get_rank(xp)
        current_streak, longest_streak = get_streak(lang, progress)

    print(f"=== {lang.capitalize()} Profile ===")
    print(f"Rank: {rank} | XP: {xp} | Streak: {current_streak} (best: {longest_streak})")
    print()

    if achievements:
        print("Achievements:")
        for ach in achievements:
            print(f"  [*] {ach['name']}: {ach['desc']}")
    else:
        print("No achievements yet. Keep coding!")
    print()


def print_all_achievements(user_id=None):
    """Print achievements for all languages."""
    for lang in ["python", "c", "java"]:
        print_achievements(lang, user_id)


def run_trial(lang, trial_num, solution_path, user_id=None):
    """CLI formatting around run_trial_structured()."""
    result = run_trial_structured(lang, trial_num, solution_path, user_id=user_id)

    trial_data = TRIALS.get(trial_num, {})
    if trial_data:
        print(f"=== {trial_data.get('title', f'Trial {trial_num}')} ===")
        if trial_data.get("lesson"):
            # Show lesson for the current language
            lesson = trial_data["lesson"].get(lang, "")
            if lesson:
                # Handle encoding issues on Windows console (emojis in cp1252)
                try:
                    print(f"[Lesson] {lesson}")
                except UnicodeEncodeError:
                    # Replace emojis with ASCII equivalents
                    ascii_lesson = lesson.replace("🎯", "[TARGET]").replace("💡", "[TIP]").replace("🔑", "[KEY]").replace("✅", "[OK]").replace("❌", "[X]").replace("🐛", "[BUG]").replace("💭", "[NOTE]")
                    print(f"[Lesson] {ascii_lesson}")
                print()
        print(trial_data.get("narrative", ""))
        print()

    if not result["ok"]:
        print(result["error"])
        return

    attempt = result.get("attempt_num", 1)
    print(f"Attempt #{attempt}")

    if result["passed"]:
        total_cases = len(result.get("results", []))
        print(f"--- All {total_cases} check(s) passed ---")
        print(">> The examiner nods. Trial passed -- you're through to the next phase.")

        xp = result.get("xp_awarded", 0)
        if xp > 0:
            print(f"+{xp} XP")

        if result.get("leveled_up"):
            lvl = level_for_trial(trial_num)
            lvl_name = LEVELS.get(lvl, {}).get("name", "Unknown")
            print()
            print(f"*** LEVEL UP -- Level {lvl}: {lvl_name} complete! ***")

        # Show rank and streak
        if user_id is not None:
            total_xp = get_total_xp_db(user_id, lang)
            rank = get_rank_db(user_id)
            current_streak, longest_streak = get_streak_db(user_id)
        else:
            progress = load_progress()
            total_xp = get_total_xp(lang, progress)
            rank = get_rank(total_xp)
            current_streak, longest_streak = get_streak(lang, progress)
        print(f"Rank: {rank} | Total XP: {total_xp} | Streak: {current_streak} (best: {longest_streak})")

        # Check for new achievements
        if user_id is not None:
            achievements = get_achievements_db(user_id, lang)
        else:
            progress = load_progress()
            achievements = get_achievements(lang, progress)
        if achievements:
            print("\nAchievements:")
            for ach in achievements:
                print(f"  [*] {ach['name']}: {ach['desc']}")

        print()
        show_progress(user_id)
    else:
        if result.get("structural_note"):
            print(f">> {result['structural_note']}")
            print()
        for i, r in enumerate(result.get("results", [])):
            if r["passed"]:
                continue
            print(f"--- Case {i+1} failed ---")
            if r["stdin"]:
                print(f"Input given: {r['stdin']!r}")
            print(f"Expected: {r['expected']!r}")
            print(f"Got:      {r['actual']!r}")
            if r["hint"]:
                print(f"Hint: {r['hint']}")
            print()
        passed_count = sum(1 for r in result.get("results", []) if r["passed"])
        total = len(result.get("results", []))
        print(f">> The examiner shakes his head. {passed_count}/{total} "
              f"checks passed -- try again.")


def print_projects(user_id=None):
    """List available capstone projects."""
    from engine.core import current_level, load_progress
    from engine.projects import is_project_unlocked

    progress = load_progress()
    projects = list_projects()

    print("=== Capstone Projects ===\n")
    for lang in ["python", "c", "java"]:
        print(f"\n{lang.upper()}:")
        if user_id is not None:
            # For database mode, get level from database
            curr_level = current_level(lang, user_id=user_id)
        else:
            curr_level = current_level(lang, progress)

        for p in projects:
            unlocked, reason = is_project_unlocked(lang, p["project_id"], progress if user_id is None else None)
            if user_id is not None:
                # Check using current level from database
                unlocked = curr_level >= p["required_level"]
                reason = f"Complete Level {p['required_level']} first (currently at Level {curr_level})" if not unlocked else ""

            if not unlocked:
                print(f"  [LOCKED] {p['title']} -- {reason}")
            else:
                status = get_project_status(lang, p["project_id"])
                attempts = status.get("attempts_used", 0)
                max_a = p["max_attempts"]
                state = status.get("status", "available")
                icon = "[PASS]" if state == "passed" else "[WORK]" if state == "in_progress" else "[READY]"
                print(f"  {icon} {p['title']} -- {state} ({attempts}/{max_a} attempts)")


def start_project_cli(lang, project_id, user_id=None):
    """Start a capstone project."""
    result = start_project(lang, project_id)
    if not result["ok"]:
        print(f"Error: {result['error']}")
        return

    print(f"Started project: {project_id}")
    print(f"Working directory: {result['working_dir']}")
    print(f"Entry point: {result['entry_point']}")
    print(f"Max attempts: {result['max_attempts']}")
    print("\nFiles created:")
    for fname in result["files"]:
        print(f"  {fname}")
    print("\nEdit the files in your IDE, then submit with:")
    print(f"  python checker.py --submit-project {project_id} --lang {lang}")


def submit_project_cli(lang, project_id, user_id=None):
    """Submit project for grading."""
    project = get_project(project_id)
    if not project:
        print(f"Project {project_id} not found")
        return

    # Read all files from working directory
    working_dir = os.path.join("projects", "active", lang, project_id)
    if not os.path.exists(working_dir):
        print("Project not started. Run --start-project first.")
        return

    files = {}
    for root, dirs, filenames in os.walk(working_dir):
        # Skip __pycache__ directories
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for fname in filenames:
            # Skip compiled Python files
            if fname.endswith((".pyc", ".pyo")):
                continue
            fpath = os.path.join(root, fname)
            rel = os.path.relpath(fpath, working_dir)
            with open(fpath, "r", encoding="utf-8") as f:
                files[rel] = f.read()

    print(f"Submitting {len(files)} files...")
    result = submit_project(lang, project_id, files)

    if not result["ok"]:
        print(f"Error: {result['error']}")
        return

    r = result["result"]
    print(f"\n=== Submission Result (Attempt {r['attempt']}) ===")
    print(f"Score: {r['score']:.1f}%")
    print(f"Passed: {'YES' if r['passed'] else 'NO'}")
    print(f"Attempts remaining: {result['attempts_remaining']}")

    print("\nTest Summary:")
    for suite, data in r["test_results"].items():
        print(f"  {suite}: {data['passed']}/{data['total']} (weight: {data['weight']})")

    fb = result["feedback"]
    print(f"\nFeedback: {fb['overall']}")
    if fb["hints"]:
        print("Hints revealed:")
        for h in fb["hints"]:
            print(f"  - {h}")
    if fb["next_steps"]:
        print("Next steps:")
        for s in fb["next_steps"]:
            print(f"  - {s}")


def project_status_cli(lang, project_id, user_id=None):
    """Show project status."""
    status = get_project_status(lang, project_id)
    if not status["ok"]:
        print(f"Error: {status['error']}")
        return

    project = get_project(project_id)
    if not project:
        print(f"Project {project_id} not found")
        return

    print(f"=== {project.title} ===")
    print(f"Status: {status['status']}")
    if status["locked"]:
        print(f"Locked: {status['lock_reason']}")
        return

    print(f"Attempts: {status['attempts_used']}/{status['max_attempts']}")
    if status["started_at"]:
        print(f"Started: {status['started_at']}")

    if status["last_result"]:
        r = status["last_result"]
        print(f"\nLast Submission (Attempt {r['attempt']}):")
        print(f"  Score: {r['score']:.1f}%")
        print(f"  Passed: {'YES' if r['passed'] else 'NO'}")
        print(f"  Submitted: {r['submitted_at']}")
        for suite, data in r["test_results"].items():
            print(f"  {suite}: {data['passed']}/{data['total']} (weight: {data['weight']})")


def main():
    parser = argparse.ArgumentParser(description="HxH Coding Trials engine")
    parser.add_argument("--check-setup", action="store_true",
                         help="Check which language toolchains are installed")
    parser.add_argument("--progress", action="store_true",
                         help="Show your progress across all trials")
    parser.add_argument("--about", action="store_true",
                         help="Show your level and overall progress")
    parser.add_argument("--notes", action="store_true",
                         help="List your saved notes")
    parser.add_argument("--add-note", metavar="TEXT",
                         help="Save a note for later")
    parser.add_argument("--achievements", action="store_true",
                         help="Show your achievements (use with --lang for specific language)")
    parser.add_argument("--rank", action="store_true",
                         help="Show your rank and XP (use with --lang for specific language)")
    parser.add_argument("--lang", choices=["python", "c", "java"],
                         help="Language to run your solution in")
    parser.add_argument("--trial", type=int, help="Trial number to attempt")

    # Project commands
    parser.add_argument("--list-projects", action="store_true",
                         help="List available capstone projects")
    parser.add_argument("--start-project", metavar="PROJECT_ID",
                         help="Start a capstone project")
    parser.add_argument("--submit-project", metavar="PROJECT_ID",
                         help="Submit a capstone project for grading")
    parser.add_argument("--project-status", metavar="PROJECT_ID",
                         help="Show project status and submission history")

    # Documentation currency commands
    parser.add_argument("--doc-currency", metavar="LANG",
                         help="Generate updated reference notes from official docs (python, c, java)")
    parser.add_argument("--doc-sources", action="store_true",
                         help="List configured documentation sources")

    # Auth commands
    parser.add_argument("--register", nargs=2, metavar=("USERNAME", "PASSWORD"),
                         help="Register a new user")
    parser.add_argument("--login", nargs=2, metavar=("USERNAME", "PASSWORD"),
                         help="Login with username and password")
    parser.add_argument("--logout", action="store_true",
                         help="Logout current user")
    parser.add_argument("--whoami", action="store_true",
                         help="Show current user")

    args = parser.parse_args()

    # Auth commands
    if args.register:
        username, password = args.register
        result = auth.register_user(username, password)
        if result["ok"]:
            print(result["message"])
        else:
            print(f"Error: {result['error']}")
        return

    if args.login:
        username, password = args.login
        result = auth.login_user(username, password)
        if result["ok"]:
            print(result["message"])
        else:
            print(f"Error: {result['error']}")
        return

    if args.logout:
        result = auth.logout_user()
        print(result["message"])
        return

    if args.whoami:
        user_id = get_current_user_id()
        if user_id:
            user = auth.get_user_profile(user_id)
            if user:
                print(f"Logged in as: {user['username']} (ID: {user['id']})")
                print(f"Rank: {user['rank']} | XP: {user['xp']} | Streak: {user['daily_streak']}")
            else:
                print("Session invalid. Please login again.")
        else:
            print("Not logged in. Use --login or --register.")
        return

    # Check if user is logged in for commands that need it
    user_id = get_current_user_id()
    if user_id is None and any([args.progress, args.about, args.notes, args.add_note,
                                 args.achievements, args.rank, args.list_projects,
                                 args.start_project, args.submit_project, args.project_status,
                                 args.lang and args.trial]):
        print("Please login first with --login USERNAME PASSWORD or register with --register USERNAME PASSWORD")
        return

    if args.add_note:
        note = add_note(args.add_note, user_id=user_id)
        if note:
            text = note.get('content', note.get('text', ''))
            print(f"Saved note [{note['id']}]: {text}")
        else:
            print("Can't save an empty note.")
        return

    if args.notes:
        print_notes(user_id)
        return

    if args.about:
        print_about(user_id)
        return

    if args.progress:
        show_progress(user_id)
        return

    if args.achievements:
        if args.lang:
            print_achievements(args.lang, user_id)
        else:
            print_all_achievements(user_id)
        return

    if args.rank:
        if args.lang:
            print(f"{args.lang.capitalize()}: Rank {get_rank_db(user_id)} | XP: {get_total_xp_db(user_id, args.lang)} | Streak: {get_streak_db(user_id)[0]}")
        else:
            for lang in ["python", "c", "java"]:
                print(f"{lang.capitalize()}: Rank {get_rank_db(user_id)} | XP: {get_total_xp_db(user_id, lang)} | Streak: {get_streak_db(user_id)[0]}")
        return

    # Project commands
    if args.list_projects:
        print_projects(user_id)
        return

    if args.start_project:
        if not args.lang:
            print("Error: --lang required with --start-project")
            return
        start_project_cli(args.lang, args.start_project, user_id)
        return

    if args.submit_project:
        if not args.lang:
            print("Error: --lang required with --submit-project")
            return
        submit_project_cli(args.lang, args.submit_project, user_id)
        return

    if args.project_status:
        if not args.lang:
            print("Error: --lang required with --project-status")
            return
        project_status_cli(args.lang, args.project_status, user_id)
        return

    if args.doc_sources:
        from engine import doc_currency
        sources = doc_currency.list_doc_sources()
        print("Configured Documentation Sources:")
        for src in sources:
            print(f"  [{src['language']}] {src['name']}: {src['url']}")
        return

    if args.doc_currency:
        lang = args.doc_currency.lower()
        if lang not in ["python", "c", "java"]:
            print("Error: Language must be python, c, or java")
            return
        from engine import doc_currency
        notes = doc_currency.generate_reference_notes(lang)
        print(notes)
        return

    if args.check_setup:
        check_setup()
        return

    if args.about:
        print_welcome(user_id)
        return

    if not (args.lang and args.trial):
        # No specific command - show welcome for new users, help for returning
        overview = get_overview(user_id)
        total_passed = sum(info['passed_count'] for info in overview["per_language"].values())
        if total_passed == 0:
            print_welcome(user_id)
        else:
            check_setup()
            print("Run again with --lang <python|c|java> --trial <number> "
                  "to attempt a trial, --progress for status, --about for "
                  "your level, --notes for saved notes, --achievements for "
                  "achievements, or --rank for XP/rank.")
            print("\nProject commands:")
            print("  --list-projects          List available capstone projects")
            print("  --start-project <id>     Start a capstone project")
            print("  --submit-project <id>    Submit a capstone project")
            print("  --project-status <id>    Show project status")
            print("\nAuth commands:")
            print("  --register <user> <pass>  Register new user")
            print("  --login <user> <pass>     Login")
            print("  --logout                  Logout")
            print("  --whoami                  Show current user")
        return

    solution_path = solution_path_for(args.lang, args.trial)
    run_trial(args.lang, args.trial, solution_path, user_id)


if __name__ == "__main__":
    main()