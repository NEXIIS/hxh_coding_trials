"""
Project-based learning engine - capstone projects, submissions, grading.
"""
import contextlib
import json
import os
import shutil
import subprocess
import sys
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from enum import Enum
from typing import Any

# tomllib is in stdlib since Python 3.11
try:
    import tomllib  # type: ignore[attr-defined]
except ImportError:
    import tomli as tomllib  # type: ignore[no-redef,attr-defined]

from .core import (
    check_uses_function_c,
    check_uses_function_java,
    check_uses_function_python,
    current_level,
    load_progress,
)
from .loader import _trials_root


class ProjectStatus(Enum):
    LOCKED = "locked"
    AVAILABLE = "available"
    IN_PROGRESS = "in_progress"
    SUBMITTED = "submitted"
    GRADED = "graded"
    PASSED = "passed"
    EXHAUSTED = "exhausted"


@dataclass
class ProjectDefinition:
    project_id: str
    title: str
    project_type: str
    required_level: int
    max_attempts: int
    estimated_hours: int
    narrative: str
    structure: dict
    requirements: list[str]
    grading: dict
    hints: dict
    validation_hints: dict


@dataclass
class SubmissionResult:
    attempt: int
    passed: bool
    score: float
    test_results: dict
    hints_revealed: list[str]
    feedback: str
    submitted_at: str
    time_spent_seconds: int | None = None


@dataclass
class ProjectProgress:
    project_id: str
    lang: str
    status: ProjectStatus
    started_at: str | None = None
    attempts: list[SubmissionResult] | None = None
    current_attempt: int = 0
    working_dir: str | None = None
    total_time_seconds: int = 0

    def __post_init__(self):
        if self.attempts is None:
            self.attempts = []


PROJECTS_DIR = "projects"
ACTIVE_DIR = os.path.join(PROJECTS_DIR, "active")
SUBMISSIONS_DIR = os.path.join(PROJECTS_DIR, "submissions")
PROJECT_PROGRESS_FILE = "project_progress.json"
PROJECT_LOCK_FILE = ".hxh_project_lock"


def _project_progress_file() -> str:
    return PROJECT_PROGRESS_FILE


def _project_lock_file() -> str:
    return PROJECT_LOCK_FILE


@contextlib.contextmanager
def _project_locked(timeout=5, poll_interval=0.05):
    """File lock for project operations."""
    deadline = time.time() + timeout
    acquired = False
    while time.time() < deadline:
        try:
            fd = os.open(_project_lock_file(), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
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
                os.remove(_project_lock_file())
            except OSError:
                pass


def load_all_projects() -> dict[str, ProjectDefinition]:
    """Load all project definitions from projects/ directory."""
    projects: dict[str, ProjectDefinition] = {}
    root = _trials_root().parent / PROJECTS_DIR
    if not root.exists():
        return projects

    for project_dir in sorted(root.iterdir()):
        if not project_dir.is_dir() or project_dir.name in ("active", "submissions", "templates"):
            continue
        toml_file = project_dir / "project.toml"
        if toml_file.exists():
            with open(toml_file, "rb") as f:
                data = tomllib.load(f)
            meta = data["metadata"]
            projects[meta["project_id"]] = ProjectDefinition(
                project_id=meta["project_id"],
                title=meta["title"],
                project_type=meta.get("project_type", "capstone"),
                required_level=meta.get("required_level", 10),
                max_attempts=meta.get("max_attempts", 4),
                estimated_hours=meta.get("estimated_hours", 8),
                narrative=data["narrative"]["text"],
                structure=data["structure"],
                requirements=data["requirements"],
                grading=data["grading"],
                hints=data.get("hints", {}),
                validation_hints=data.get("validation_hints", {}),
            )
    return projects


def get_project(project_id: str) -> ProjectDefinition | None:
    return load_all_projects().get(project_id)


def list_projects() -> list[dict]:
    """List all projects with metadata for UI."""
    projects = load_all_projects()
    return [
        {
            "project_id": p.project_id,
            "title": p.title,
            "type": p.project_type,
            "required_level": p.required_level,
            "max_attempts": p.max_attempts,
            "estimated_hours": p.estimated_hours,
        }
        for p in projects.values()
    ]


def is_project_unlocked(lang: str, project_id: str, progress=None) -> tuple[bool, str]:
    """Check if project is unlocked for a language."""
    project = get_project(project_id)
    if not project:
        return False, "Project not found"

    if progress is None:
        progress = load_progress()

    current_lvl = current_level(lang, progress)
    if current_lvl < project.required_level:
        return False, f"Complete Level {project.required_level} first (currently at Level {current_lvl})"

    return True, ""


def start_project(lang: str, project_id: str) -> dict:
    """Initialize a project working directory for the learner."""
    project = get_project(project_id)
    if not project:
        return {"ok": False, "error": "Project not found"}

    unlocked, reason = is_project_unlocked(lang, project_id)
    if not unlocked:
        return {"ok": False, "error": reason, "locked": True}

    project_root = _trials_root().parent / PROJECTS_DIR / project_id
    starter_dir = project_root / "starter"
    lang_dir = os.path.join(ACTIVE_DIR, lang, project_id)

    if os.path.exists(lang_dir):
        shutil.rmtree(lang_dir)

    if not starter_dir.exists():
        return {"ok": False, "error": f"Starter template not found at {starter_dir}"}

    shutil.copytree(starter_dir, lang_dir)

    with _project_locked() as acquired:
        if not acquired:
            return {"ok": False, "error": "Could not acquire lock"}

        proj_progress = load_project_progress()
        key = f"{lang}:{project_id}"

        if key not in proj_progress:
            proj_progress[key] = ProjectProgress(
                project_id=project_id,
                lang=lang,
                status=ProjectStatus.IN_PROGRESS,
                started_at=datetime.now(timezone.utc).isoformat(),
                working_dir=lang_dir,
            )
        else:
            pp = proj_progress[key]
            pp.status = ProjectStatus.IN_PROGRESS
            pp.working_dir = lang_dir

        save_project_progress(proj_progress)

    files = {}
    for root, dirs, filenames in os.walk(lang_dir):
        for fname in filenames:
            fpath = os.path.join(root, fname)
            rel_path = os.path.relpath(fpath, lang_dir)
            with open(fpath, "r", encoding="utf-8") as f:
                files[rel_path] = f.read()

    return {
        "ok": True,
        "project_id": project_id,
        "working_dir": lang_dir,
        "files": files,
        "entry_point": project.structure["entry_point"],
        "max_attempts": project.max_attempts,
    }


def submit_project(lang: str, project_id: str, files: dict[str, str]) -> dict:
    """Submit project for grading."""
    project = get_project(project_id)
    if not project:
        return {"ok": False, "error": "Project not found"}

    with _project_locked() as acquired:
        if not acquired:
            return {"ok": False, "error": "Could not acquire lock"}

        proj_progress = load_project_progress()
        key = f"{lang}:{project_id}"

        if key not in proj_progress:
            return {"ok": False, "error": "Project not started. Call start_project first."}

        pp = proj_progress[key]

        if pp.current_attempt >= project.max_attempts:
            return {"ok": False, "error": f"Max attempts ({project.max_attempts}) reached", "exhausted": True}

        if pp.status == ProjectStatus.EXHAUSTED:
            return {"ok": False, "error": "No attempts remaining", "exhausted": True}

        attempt_num = pp.current_attempt + 1
        submission_dir = os.path.join(SUBMISSIONS_DIR, lang, project_id, f"attempt_{attempt_num}", "code")
        os.makedirs(submission_dir, exist_ok=True)

        for rel_path, content in files.items():
            fpath = os.path.join(submission_dir, rel_path)
            os.makedirs(os.path.dirname(fpath), exist_ok=True)
            with open(fpath, "w", encoding="utf-8") as f:
                f.write(content)

        result = grade_submission(project, lang, submission_dir, attempt_num)

        result_path = os.path.join(SUBMISSIONS_DIR, lang, project_id, f"attempt_{attempt_num}", "results.json")
        with open(result_path, "w", encoding="utf-8") as f:
            json.dump(asdict(result), f, indent=2)

        feedback = generate_feedback(project, result, attempt_num)
        feedback_path = os.path.join(SUBMISSIONS_DIR, lang, project_id, f"attempt_{attempt_num}", "feedback.json")
        with open(feedback_path, "w", encoding="utf-8") as f:
            json.dump(feedback, f, indent=2)

        if pp.attempts is None:
            pp.attempts = []
        pp.attempts.append(result)
        pp.current_attempt = attempt_num
        pp.status = ProjectStatus.GRADED
        if result.passed:
            pp.status = ProjectStatus.PASSED
        elif attempt_num >= project.max_attempts:
            pp.status = ProjectStatus.EXHAUSTED

        save_project_progress(proj_progress)

        return {
            "ok": True,
            "result": asdict(result),
            "feedback": feedback,
            "attempts_remaining": project.max_attempts - attempt_num,
        }


def grade_submission(project: ProjectDefinition, lang: str, submission_dir: str, attempt_num: int) -> SubmissionResult:
    """Run all test suites and compute score."""
    test_results = {}
    total_weight = 0
    earned_weight = 0.0

    for suite in project.grading["test_suites"]:
        suite_name = suite["name"]
        weight = suite["weight"]
        total_weight += weight

        if suite.get("checker") == "ruff":
            passed, details = run_style_check(submission_dir, lang)
        elif suite_name == "function_enforcement":
            passed, details = run_function_check(project, lang, submission_dir)
        else:
            test_path = os.path.join(_trials_root().parent, PROJECTS_DIR, project.project_id, "reference", suite["path"])
            if not os.path.exists(test_path):
                test_path = os.path.join(_trials_root().parent, PROJECTS_DIR, project.project_id, "starter", suite["path"])
            passed, details = run_test_suite(lang, submission_dir, test_path)

        suite_score = (details.get("passed", 0) / max(details.get("total", 1), 1)) * weight
        earned_weight += suite_score
        test_results[suite_name] = {
            "passed": details.get("passed", 0),
            "total": details.get("total", 0),
            "weight": weight,
            "score": suite_score,
            "details": details.get("details", []),
        }

    final_score = (earned_weight / total_weight * 100) if total_weight > 0 else 0
    passed = final_score >= 70

    hints_revealed = []
    for i in range(1, attempt_num + 1):
        hint_key = f"attempt_{i}"
        if hint_key in project.hints:
            hints_revealed.append(project.hints[hint_key])

    return SubmissionResult(
        attempt=attempt_num,
        passed=passed,
        score=final_score,
        test_results=test_results,
        hints_revealed=hints_revealed,
        feedback="",
        submitted_at=datetime.now(timezone.utc).isoformat(),
    )


def run_test_suite(lang: str, submission_dir: str, test_path: str) -> tuple[bool, dict]:
    """Run a pytest test suite against submitted code."""
    if not os.path.exists(test_path):
        return False, {"passed": 0, "total": 0, "details": [f"Test file not found: {test_path}"]}

    test_dest = os.path.join(submission_dir, "test_grader.py")
    shutil.copy(test_path, test_dest)

    if lang == "python":
        # Use just the filename since cwd is set to submission_dir
        # Note: -q (quiet) is NOT used because it hides PASSED/FAILED text needed for parsing
        cmd = [sys.executable, "-m", "pytest", "test_grader.py", "-v", "--tb=short", "-x"]
    else:
        return False, {"passed": 0, "total": 0, "details": ["C/Java grading not yet implemented"]}

    try:
        result = subprocess.run(cmd, check=False, cwd=submission_dir, capture_output=True, text=True, timeout=60)
        passed = result.returncode == 0

        # Parse pytest output for pass/fail counts
        stdout = result.stdout
        passed_count = stdout.count(" PASSED")
        failed_count = stdout.count(" FAILED")
        error_count = stdout.count(" ERROR")
        total_count = passed_count + failed_count + error_count
        details = []

        # Extract failure details
        if not passed:
            lines = stdout.split("\n")
            in_failure = False
            for line in lines:
                if "FAILED" in line or "ERROR" in line:
                    in_failure = True
                    details.append(line.strip())
                elif in_failure and line.strip() and not line.startswith(" "):
                    in_failure = False

        return passed, {"passed": passed_count, "total": total_count, "details": details}
    except subprocess.TimeoutExpired:
        return False, {"passed": 0, "total": 0, "details": ["Test timeout"]}
    except (subprocess.SubprocessError, OSError) as e:
        return False, {"passed": 0, "total": 0, "details": [str(e)]}


def run_style_check(submission_dir: str, lang: str) -> tuple[bool, dict]:
    """Run style checker (ruff for Python)."""
    if lang != "python":
        return True, {"passed": 1, "total": 1, "details": ["Style check skipped for non-Python"]}

    try:
        result = subprocess.run(
            [sys.executable, "-m", "ruff", "check", submission_dir],
            check=False,
            capture_output=True, text=True, timeout=30
        )
        passed = result.returncode == 0
        issues = result.stdout.strip().split("\n") if result.stdout.strip() else []
        return passed, {"passed": 1 if passed else 0, "total": 1, "details": issues}
    except (subprocess.SubprocessError, OSError):
        return True, {"passed": 1, "total": 1, "details": ["Style check unavailable"]}


def run_function_check(project: ProjectDefinition, lang: str, submission_dir: str) -> tuple[bool, dict]:
    """Check that required functions are defined and used."""
    entry_point = project.structure["entry_point"]
    main_file = os.path.join(submission_dir, entry_point)

    if not os.path.exists(main_file):
        return False, {"passed": 0, "total": 1, "details": ["Entry point not found"]}

    with open(main_file, "r") as f:
        source = f.read()

    if lang == "python":
        ok = check_uses_function_python(source)
    elif lang == "c":
        ok = check_uses_function_c(source)
    elif lang == "java":
        ok = check_uses_function_java(source)
    else:
        ok = True

    return ok, {"passed": 1 if ok else 0, "total": 1, "details": [] if ok else ["No function defined and called"]}


def generate_feedback(project: ProjectDefinition, result: SubmissionResult, attempt_num: int) -> dict:
    """Generate structured feedback for the learner."""
    feedback: dict[str, Any] = {
        "overall": "Great job!" if result.passed else "Keep trying!",
        "score": result.score,
        "passed": result.passed,
        "test_summary": {},
        "hints": result.hints_revealed,
        "next_steps": [],
    }

    for suite_name, suite_result in result.test_results.items():
        feedback["test_summary"][suite_name] = {
            "score": f"{suite_result['score']:.1f}/{suite_result['weight']}",
            "passed": f"{suite_result['passed']}/{suite_result['total']}",
        }
        if suite_result["passed"] < suite_result["total"]:
            feedback["next_steps"].append(f"Fix failing tests in {suite_name}")

    if not result.passed:
        if attempt_num < project.max_attempts:
            feedback["next_steps"].append(f"Attempt {attempt_num + 1}/{project.max_attempts} available")
            next_hint_key = f"attempt_{attempt_num + 1}"
            if next_hint_key in project.hints:
                feedback["next_steps"].append(f"Hint: {project.hints[next_hint_key]}")
        else:
            feedback["next_steps"].append("No attempts remaining. Review the reference solution.")

    return feedback


def load_project_progress() -> dict[str, ProjectProgress]:
    path = _project_progress_file()
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            result = {}
            for k, v in data.items():
                v["status"] = ProjectStatus(v["status"])
                v["attempts"] = [SubmissionResult(**a) for a in v.get("attempts", [])]
                result[k] = ProjectProgress(**v)
            return result
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


def save_project_progress(progress: dict[str, ProjectProgress]):
    path = _project_progress_file()
    tmp_path = path + ".tmp"

    def serialize(obj):
        if isinstance(obj, ProjectProgress):
            d = asdict(obj)
            d["status"] = obj.status.value
            d["attempts"] = [asdict(a) for a in obj.attempts]
            return d
        return obj

    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump({k: serialize(v) for k, v in progress.items()}, f, indent=2)
    os.replace(tmp_path, path)


def get_project_status(lang: str, project_id: str) -> dict:
    """Get current project status for UI."""
    project = get_project(project_id)
    if not project:
        return {"ok": False, "error": "Project not found"}

    unlocked, reason = is_project_unlocked(lang, project_id)

    proj_progress = load_project_progress()
    key = f"{lang}:{project_id}"
    pp = proj_progress.get(key)

    if not pp:
        return {
            "ok": True,
            "project_id": project_id,
            "status": ProjectStatus.LOCKED.value if not unlocked else ProjectStatus.AVAILABLE.value,
            "locked": not unlocked,
            "lock_reason": reason,
            "attempts_used": 0,
            "max_attempts": project.max_attempts,
        }

    return {
        "ok": True,
        "project_id": project_id,
        "status": pp.status.value,
        "locked": not unlocked,
        "lock_reason": reason,
        "attempts_used": pp.current_attempt,
        "max_attempts": project.max_attempts,
        "started_at": pp.started_at,
        "working_dir": pp.working_dir,
        "last_result": asdict(pp.attempts[-1]) if pp.attempts else None,
    }