"""
Unit tests for the project-based learning system.
"""
import os
import sys
from datetime import datetime, timezone

import pytest

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import engine.core
import engine.projects


class TestProjectDefinitions:
    """Tests for project definitions loading."""

    def test_load_all_projects(self):
        """Should load at least the hunter-portfolio-tracker project."""
        projects = engine.projects.load_all_projects()
        assert "hunter-portfolio-tracker" in projects

    def test_project_has_required_fields(self):
        """Project should have all required fields."""
        project = engine.projects.get_project("hunter-portfolio-tracker")
        assert project is not None
        assert project.project_id == "hunter-portfolio-tracker"
        assert project.title == "Hunter Portfolio Tracker"
        assert project.required_level == 10
        assert project.max_attempts == 4
        assert len(project.structure["files"]) > 0
        assert "unit" in [s["name"] for s in project.grading["test_suites"]]

    def test_list_projects(self):
        """list_projects should return project metadata."""
        projects = engine.projects.list_projects()
        assert len(projects) >= 1
        for p in projects:
            assert "project_id" in p
            assert "title" in p
            assert "required_level" in p
            assert "max_attempts" in p


class TestProjectUnlocking:
    """Tests for project unlocking logic."""

    def test_project_locked_before_required_level(self):
        """Project should be locked if level requirement not met."""
        # Create progress with only level 1 complete
        progress = {
            "python": {
                "1": {"passed_at": "2024-01-01T00:00:00Z"},
            }
        }
        unlocked, reason = engine.projects.is_project_unlocked("python", "hunter-portfolio-tracker", progress)
        assert not unlocked
        assert "Level 10" in reason

    def test_project_unlocked_after_required_level(self):
        """Project should unlock after completing required level."""
        # Mock progress with level 10 complete
        # Level 10 has trial 19, and all previous levels must be complete too
        # Let's create progress with all trials up to level 10
        # Note: Level 0 now has trials 100-104 (5 trials)
        progress = {
            "python": {
                "100": {"passed_at": "2024-01-01T00:00:00Z"},
                "101": {"passed_at": "2024-01-01T00:00:00Z"},
                "102": {"passed_at": "2024-01-01T00:00:00Z"},
                "103": {"passed_at": "2024-01-01T00:00:00Z"},
                "104": {"passed_at": "2024-01-01T00:00:00Z"},
                "1": {"passed_at": "2024-01-01T00:00:00Z"},
                "2": {"passed_at": "2024-01-01T00:00:00Z"},
                "3": {"passed_at": "2024-01-01T00:00:00Z"},
                "4": {"passed_at": "2024-01-01T00:00:00Z"},
                "5": {"passed_at": "2024-01-01T00:00:00Z"},
                "6": {"passed_at": "2024-01-01T00:00:00Z"},
                "20": {"passed_at": "2024-01-01T00:00:00Z"},
                "21": {"passed_at": "2024-01-01T00:00:00Z"},
                "22": {"passed_at": "2024-01-01T00:00:00Z"},
                "7": {"passed_at": "2024-01-01T00:00:00Z"},
                "8": {"passed_at": "2024-01-01T00:00:00Z"},
                "9": {"passed_at": "2024-01-01T00:00:00Z"},
                "10": {"passed_at": "2024-01-01T00:00:00Z"},
                "11": {"passed_at": "2024-01-01T00:00:00Z"},
                "12": {"passed_at": "2024-01-01T00:00:00Z"},
                "13": {"passed_at": "2024-01-01T00:00:00Z"},
                "14": {"passed_at": "2024-01-01T00:00:00Z"},
                "15": {"passed_at": "2024-01-01T00:00:00Z"},
                "16": {"passed_at": "2024-01-01T00:00:00Z"},
                "17": {"passed_at": "2024-01-01T00:00:00Z"},
                "18": {"passed_at": "2024-01-01T00:00:00Z"},
                "19": {"passed_at": "2024-01-01T00:00:00Z"},
            }
        }
        unlocked, reason = engine.projects.is_project_unlocked("python", "hunter-portfolio-tracker", progress)
        assert unlocked
        assert reason == ""


class TestProjectStart:
    """Tests for starting a project."""

    def test_start_project_creates_working_directory(self, tmp_path, monkeypatch):
        """start_project should create working directory from starter template."""
        # Create a complete test project structure in tmp_path
        test_projects_dir = tmp_path / "projects"
        test_active_dir = test_projects_dir / "active"
        test_submissions_dir = test_projects_dir / "submissions"
        test_project_dir = test_projects_dir / "test-project"
        test_starter_dir = test_project_dir / "starter"

        # Create directory structure
        (test_starter_dir / "models").mkdir(parents=True)
        (test_starter_dir / "services").mkdir(parents=True)
        (test_starter_dir / "tests").mkdir(parents=True)

        # Create minimal project.toml
        (test_project_dir / "project.toml").write_text("""
[metadata]
project_id = "test-project"
title = "Test Project"
project_type = "capstone"
required_level = 0
max_attempts = 3
estimated_hours = 1

[narrative]
text = "Test project"

[structure]
entry_point = "main.py"
files = ["main.py"]

[requirements]
skills = ["functions"]

[grading]
test_suites = [
    { name = "unit", path = "tests/test.py", weight = 100 },
]

[hints]
attempt_1 = "Hint 1"

[validation_hints]
python = "print('hello')"
""")

        # Create starter main.py
        (test_starter_dir / "main.py").write_text("print('hello')")

        # Create test file
        (test_starter_dir / "tests" / "test.py").write_text("def test(): assert True")

        # Create __init__ files
        (test_starter_dir / "models" / "__init__.py").write_text("")
        (test_starter_dir / "services" / "__init__.py").write_text("")
        (test_starter_dir / "tests" / "__init__.py").write_text("")

        # Monkeypatch the paths
        ep = engine.projects
        el = engine.loader
        monkeypatch.setattr(ep, "ACTIVE_DIR", str(test_active_dir))
        monkeypatch.setattr(ep, "SUBMISSIONS_DIR", str(test_submissions_dir))
        monkeypatch.setattr(ep, "PROJECT_PROGRESS_FILE", str(tmp_path / "project_progress.json"))
        monkeypatch.setattr(ep, "PROJECT_LOCK_FILE", str(tmp_path / ".hxh_project_lock"))
        monkeypatch.setattr(ep, "PROJECTS_DIR", "projects")

        # We need to patch _trials_root to return our test root
        def mock_trials_root():
            return test_projects_dir
        monkeypatch.setattr(ep, "_trials_root", mock_trials_root)
        monkeypatch.setattr(el, "_trials_root", mock_trials_root)

        result = ep.start_project("python", "test-project")
        assert result["ok"] is True, f"Failed: {result.get('error')}"
        assert result["working_dir"] is not None
        assert os.path.exists(result["working_dir"])
        assert "files" in result
        assert len(result["files"]) > 0
        assert "main.py" in result["files"]

    def test_start_project_fails_if_locked(self, monkeypatch):
        """start_project should fail if project is locked."""
        # Don't monkeypatch paths - use real paths but with low level progress
        # We can't easily test this without full setup, skip for now
        pytest.skip("Requires full setup")


class TestProjectSubmission:
    """Tests for project submission and grading."""

    def test_submit_project_validates_attempts(self, tmp_path, monkeypatch):
        """Should reject submissions after max attempts."""
        # This requires more setup - skip for now
        pytest.skip("Requires full setup")


class TestProjectProgressPersistence:
    """Tests for project progress save/load."""

    def test_save_load_project_progress(self, tmp_path, monkeypatch):
        """Project progress should persist correctly."""
        progress_file = tmp_path / "project_progress.json"
        lock_file = tmp_path / ".hxh_project_lock"

        monkeypatch.setattr(engine.projects, "PROJECT_PROGRESS_FILE", str(progress_file))
        monkeypatch.setattr(engine.projects, "PROJECT_LOCK_FILE", str(lock_file))

        # Create progress
        prog = engine.projects.ProjectProgress(
            project_id="test-project",
            lang="python",
            status=engine.projects.ProjectStatus.IN_PROGRESS,
            started_at=datetime.now(timezone.utc).isoformat(),
        )

        engine.projects.save_project_progress({"python:test-project": prog})

        # Load it back
        loaded = engine.projects.load_project_progress()
        assert "python:test-project" in loaded
        loaded_prog = loaded["python:test-project"]
        assert loaded_prog.project_id == "test-project"
        assert loaded_prog.lang == "python"
        assert loaded_prog.status == engine.projects.ProjectStatus.IN_PROGRESS


class TestFunctionCheckIntegration:
    """Tests for function checking in projects."""

    def test_function_check_python(self):
        """Python function checker should work on project code."""
        code = """
def add(a, b):
    return a + b

print(add(1, 2))
"""
        assert engine.core.check_uses_function_python(code) is True

    def test_function_check_python_no_function(self):
        """Should reject code without functions."""
        code = """
a = 1
b = 2
print(a + b)
"""
        assert engine.core.check_uses_function_python(code) is False


class TestGitHubProjects:
    """Tests for GitHub project sourcing."""

    def test_list_sources(self):
        """Should return configured sources."""
        sources = engine.github_projects.list_sources()
        assert len(sources) >= 5
        for s in sources:
            assert "name" in s
            assert "repo" in s
            assert "language" in s


class TestDocCurrency:
    """Tests for documentation currency checking."""

    def test_list_doc_sources(self):
        """Should return configured doc sources."""
        sources = engine.doc_currency.list_doc_sources()
        assert len(sources) >= 5
        for s in sources:
            assert "name" in s
            assert "language" in s
            assert "url" in s


if __name__ == "__main__":
    pytest.main([__file__, "-v"])