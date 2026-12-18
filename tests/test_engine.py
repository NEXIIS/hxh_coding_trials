"""
Unit tests for the HxH Coding Trials engine (checker.py).

Tests the core logic: locking, progress, trial definitions, function checking.
Run with: pytest tests/test_engine.py -v
"""

import os
import shutil
import sys
import tempfile
from datetime import datetime

import pytest

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import checker
import engine.core


class TestTrialDefinitions:
    """Tests for the TRIALS dictionary structure."""

    def test_all_trials_have_required_fields(self):
        """Every trial must have title, narrative, lesson, cases."""
        required = {"title", "narrative", "lesson", "cases"}
        for num, trial in checker.TRIALS.items():
            missing = required - set(trial.keys())
            assert not missing, f"Trial {num} missing fields: {missing}"

    def test_all_trials_have_at_least_one_case(self):
        """Every trial must have at least one test case."""
        for num, trial in checker.TRIALS.items():
            assert len(trial["cases"]) > 0, f"Trial {num} has no cases"

    def test_all_cases_have_stdin_and_expected(self):
        """Every case must have stdin and expected fields."""
        for num, trial in checker.TRIALS.items():
            for i, case in enumerate(trial["cases"]):
                assert "stdin" in case, f"Trial {num} case {i} missing stdin"
                assert "expected" in case, f"Trial {num} case {i} missing expected"

    def test_lesson_has_all_three_languages(self):
        """Every trial's lesson must have python, c, java."""
        for num, trial in checker.TRIALS.items():
            for lang in ["python", "c", "java"]:
                assert lang in trial["lesson"], f"Trial {num} lesson missing {lang}"

    def test_trial_numbers_are_unique_and_positive(self):
        """Trial numbers must be unique positive integers."""
        nums = list(checker.TRIALS.keys())
        assert len(nums) == len(set(nums)), "Duplicate trial numbers"
        assert all(n > 0 for n in nums), "Trial numbers must be positive"


class TestLevelDefinitions:
    """Tests for the LEVELS dictionary structure."""

    def test_all_levels_have_name_and_trials(self):
        """Every level must have name and trials list."""
        for level_num, level in checker.LEVELS.items():
            assert "name" in level, f"Level {level_num} missing name"
            assert "trials" in level, f"Level {level_num} missing trials"

    def test_all_trials_in_levels_exist(self):
        """Every trial referenced in LEVELS must exist in TRIALS."""
        for level in checker.LEVELS.values():
            for trial_num in level["trials"]:
                assert trial_num in checker.TRIALS, f"Level references unknown trial {trial_num}"

    def test_no_trial_in_multiple_levels(self):
        """A trial should only appear in one level."""
        seen = {}
        for level_num, level in checker.LEVELS.items():
            for trial_num in level["trials"]:
                assert trial_num not in seen, f"Trial {trial_num} in levels {seen[trial_num]} and {level_num}"
                seen[trial_num] = level_num

    def test_level_for_trial_returns_correct_level(self):
        """level_for_trial should return the level containing that trial."""
        for level_num, level in checker.LEVELS.items():
            for trial_num in level["trials"]:
                assert checker.level_for_trial(trial_num) == level_num


class TestOrderedTrialSequence:
    """Tests for the play-order sequence logic."""

    def test_ordered_sequence_includes_all_trials_in_levels(self):
        """ordered_trial_sequence should include every trial from LEVELS exactly once."""
        sequence = checker.ordered_trial_sequence()
        all_level_trials = []
        for level_num in sorted(checker.LEVELS):
            all_level_trials.extend(checker.LEVELS[level_num]["trials"])
        assert sequence == all_level_trials

    def test_sequence_respects_level_order(self):
        """Trials from level N should appear before trials from level N+1."""
        sequence = checker.ordered_trial_sequence()
        level_nums = [checker.level_for_trial(t) for t in sequence]
        assert level_nums == sorted(level_nums), "Sequence doesn't respect level order"

    def test_previous_trial_in_sequence(self):
        """previous_trial_in_sequence should return the trial before in play order."""
        sequence = checker.ordered_trial_sequence()
        for i, trial_num in enumerate(sequence):
            if i == 0:
                assert checker.previous_trial_in_sequence(trial_num) is None
            else:
                assert checker.previous_trial_in_sequence(trial_num) == sequence[i - 1]

    def test_previous_trial_returns_none_for_unknown(self):
        """previous_trial_in_sequence should return None for unknown trials."""
        assert checker.previous_trial_in_sequence(999) is None


class TestLocking:
    """Tests for the is_unlocked logic."""

    def test_first_trial_always_unlocked(self):
        """The first trial in sequence should always be unlocked."""
        sequence = checker.ordered_trial_sequence()
        first = sequence[0]
        for lang in ["python", "c", "java"]:
            assert checker.is_unlocked(lang, first, progress={}), f"First trial locked for {lang}"

    def test_trial_unlocked_after_previous_passed(self):
        """A trial unlocks when the previous trial in sequence is passed."""
        sequence = checker.ordered_trial_sequence()
        for i in range(1, len(sequence)):
            prev = sequence[i - 1]
            curr = sequence[i]
            progress = {"python": {str(prev): {"passed_at": "2024-01-01T00:00:00Z"}}}
            assert checker.is_unlocked("python", curr, progress), \
                f"Trial {curr} should unlock after {prev}"

    def test_trial_locked_when_previous_not_passed(self):
        """A trial stays locked if previous trial not passed."""
        sequence = checker.ordered_trial_sequence()
        for i in range(1, len(sequence)):
            prev = sequence[i - 1]
            curr = sequence[i]
            progress = {"python": {}}  # prev not passed
            assert not checker.is_unlocked("python", curr, progress), \
                f"Trial {curr} should be locked when {prev} not passed"

    def test_locking_is_per_language(self):
        """Progress in Python shouldn't unlock trials in C."""
        sequence = checker.ordered_trial_sequence()
        curr = sequence[1]
        progress = {"python": {str(sequence[0]): {"passed_at": "2024-01-01T00:00:00Z"}}}
        assert not checker.is_unlocked("c", curr, progress), \
            "C trial should be locked even if Python passed previous"

    def test_unknown_trial_locked(self):
        """Unknown trial numbers should be locked."""
        assert not checker.is_unlocked("python", 999, progress={})


class TestProgressTracking:
    """Tests for progress.json handling."""

    def test_load_progress_empty_file(self, tmp_path, monkeypatch):
        """load_progress should return empty dict for missing file."""
        monkeypatch.setattr(checker, "PROGRESS_FILE", str(tmp_path / "progress.json"))
        monkeypatch.setattr(engine.core, "PROGRESS_FILE", str(tmp_path / "progress.json"))
        assert checker.load_progress() == {}

    def test_save_load_progress_roundtrip(self, tmp_path, monkeypatch):
        """save_progress and load_progress should be inverses."""
        monkeypatch.setattr(checker, "PROGRESS_FILE", str(tmp_path / "progress.json"))
        monkeypatch.setattr(engine.core, "PROGRESS_FILE", str(tmp_path / "progress.json"))

        test_progress = {
            "python": {"1": {"passed_at": "2024-01-01T00:00:00Z"}},
            "c": {"2": {"passed_at": "2024-01-02T00:00:00Z"}}
        }
        checker.save_progress(test_progress)
        loaded = checker.load_progress()
        assert loaded == test_progress

    def test_mark_passed_adds_timestamp(self, tmp_path, monkeypatch):
        """mark_passed should add ISO timestamp and return tuple."""
        monkeypatch.setattr(checker, "PROGRESS_FILE", str(tmp_path / "progress.json"))
        monkeypatch.setattr(checker, "LOCK_FILE", str(tmp_path / ".hxh_lock"))
        monkeypatch.setattr(engine.core, "PROGRESS_FILE", str(tmp_path / "progress.json"))
        monkeypatch.setattr(engine.core, "LOCK_FILE", str(tmp_path / ".hxh_lock"))

        result = checker.mark_passed("python", 1)
        # New signature: (newly_passed, xp_awarded, leveled_up)
        assert result[0] is True  # newly_passed
        assert result[1] > 0  # xp_awarded

        progress = checker.load_progress()
        assert "python" in progress
        assert "1" in progress["python"]
        assert "passed_at" in progress["python"]["1"]
        assert "xp" in progress["python"]["1"]
        # Verify it's a valid ISO timestamp
        datetime.fromisoformat(progress["python"]["1"]["passed_at"].replace("Z", "+00:00"))

    def test_mark_passed_idempotent(self, tmp_path, monkeypatch):
        """mark_passed should return newly_passed=False if already passed."""
        monkeypatch.setattr(checker, "PROGRESS_FILE", str(tmp_path / "progress.json"))
        monkeypatch.setattr(checker, "LOCK_FILE", str(tmp_path / ".hxh_lock"))
        monkeypatch.setattr(engine.core, "PROGRESS_FILE", str(tmp_path / "progress.json"))
        monkeypatch.setattr(engine.core, "LOCK_FILE", str(tmp_path / ".hxh_lock"))

        checker.mark_passed("python", 1)
        result = checker.mark_passed("python", 1)
        assert result[0] is False  # newly_passed


class TestFunctionChecking:
    """Tests for the function enforcement logic."""

    def test_python_function_checker_detects_def_and_call(self):
        """Python checker should find defined and called functions."""
        code = """
def square(x):
    return x * x
print(square(5))
"""
        assert checker.check_uses_function_python(code) is True

    def test_python_function_checker_rejects_no_function(self):
        """Python checker should reject code with no function."""
        code = """
x = 5
print(x * x)
"""
        assert checker.check_uses_function_python(code) is False

    def test_python_function_checker_rejects_defined_not_called(self):
        """Python checker should reject function defined but not called."""
        code = """
def square(x):
    return x * x
# never called
"""
        assert checker.check_uses_function_python(code) is False

    def test_python_function_checker_rejects_called_not_defined(self):
        """Python checker should reject calling undefined function."""
        code = """
print(square(5))  # square not defined
"""
        assert checker.check_uses_function_python(code) is False

    def test_python_function_checker_handles_syntax_error(self):
        """Python checker should handle syntax errors gracefully."""
        code = "def square(x: return x * x"  # missing )
        assert checker.check_uses_function_python(code) is False

    def test_c_function_checker_basic(self):
        """C checker should find basic function definitions."""
        code = """
int square(int x) {
    return x * x;
}
int main() {
    printf("%d", square(5));
    return 0;
}
"""
        assert checker.check_uses_function_c(code) is True

    def test_c_function_checker_rejects_main_only(self):
        """C checker should not count main as a user function."""
        code = """
int main() {
    return 0;
}
"""
        assert checker.check_uses_function_c(code) is False

    def test_java_function_checker_basic(self):
        """Java checker should find basic method definitions."""
        code = """
public class Trial07 {
    public static int square(int x) {
        return x * x;
    }
    public static void main(String[] args) {
        System.out.println(square(5));
    }
}
"""
        assert checker.check_uses_function_java(code) is True

    def test_java_function_checker_rejects_main_only(self):
        """Java checker should not count main as a user method."""
        code = """
public class Trial07 {
    public static void main(String[] args) {
    }
}
"""
        assert checker.check_uses_function_java(code) is False


class TestDiagnoseMismatch:
    """Tests for the output mismatch diagnostic."""

    def test_exact_match_returns_none(self):
        """Exact match should return None (no hint)."""
        assert checker.diagnose_mismatch("Hello", "Hello") is None

    def test_capitalization_difference(self):
        """Capitalization difference should be detected."""
        assert checker.diagnose_mismatch("Hello", "hello") == "Looks like a capitalization difference."

    def test_spacing_difference(self):
        """Spacing difference should be detected."""
        assert checker.diagnose_mismatch("Sum: 42", "Sum:42") == "Looks like a spacing difference -- check for a missing or extra space."

    def test_other_differences_return_none(self):
        """Other differences should return None (not a code reviewer)."""
        assert checker.diagnose_mismatch("Hello", "World") is None


class TestLevelCompletion:
    """Tests for level completion logic."""

    def test_is_level_complete_all_trials_passed(self):
        """Level complete when all its trials passed."""
        progress = {"python": {"1": {}, "2": {}}}
        assert checker.is_level_complete("python", 1, progress)  # Level 1 has trial 1
        # Level 2 has trial 2 - but wait, level 2 has trial 2? Let me check...
        # Actually LEVELS[2]["trials"] = [2]
        assert checker.is_level_complete("python", 2, progress)

    def test_is_level_complete_missing_trial(self):
        """Level not complete if any trial missing."""
        progress = {"python": {"1": {}}}
        # Level 4 has trials [4, 5] - neither passed
        assert not checker.is_level_complete("python", 4, progress)

    def test_is_level_complete_empty_level_false(self):
        """Levels with no trials should return False."""
        checker.LEVELS[99] = {"name": "Empty", "trials": []}
        try:
            assert not checker.is_level_complete("python", 99, {})
        finally:
            del checker.LEVELS[99]


class TestCurrentLevel:
    """Tests for current_level computation."""

    def test_current_level_after_complete(self):
        """Current level should be one past highest complete."""
        # Level 0 + Levels 1, 2, 3 complete -> current is 4
        progress = {
            "python": {
                "100": {},  # Level 0
                "101": {},  # Level 0
                "102": {},  # Level 0
                "103": {},  # Level 0
                "104": {},  # Level 0
                "1": {},    # Level 1
                "2": {},    # Level 2
                "3": {},    # Level 3
            }
        }
        assert checker.current_level("python", progress) == 4

    def test_current_level_level_zero_incomplete(self):
        """If Level 0 incomplete, current level should be 0."""
        progress = {"python": {"1": {}, "2": {}, "3": {}}}
        # Level 0 trials (100, 101, 102) not in progress -> current is 0
        assert checker.current_level("python", progress) == 0

    def test_current_level_capped_at_max(self):
        """Current level should not exceed max defined level."""
        progress = {
            "python": {str(t): {} for t in checker.TRIALS}
        }
        max_level = max(checker.LEVELS)
        assert checker.current_level("python", progress) == max_level


class TestNotes:
    """Tests for notes.json handling."""

    def test_add_note_returns_note_with_id(self):
        """add_note should return note with auto-incrementing ID."""
        with tempfile.TemporaryDirectory() as tmp:
            orig_dir = os.getcwd()
            os.chdir(tmp)
            try:
                checker.NOTES_FILE = "test_notes.json"

                note1 = checker.add_note("First note")
                note2 = checker.add_note("Second note")

                assert note1["id"] == 1
                assert note2["id"] == 2
                assert note1["text"] == "First note"
                assert note2["text"] == "Second note"
                assert "created_at" in note1
            finally:
                os.chdir(orig_dir)
                checker.NOTES_FILE = "notes.json"

    def test_delete_note_removes_by_id(self):
        """delete_note should remove note by ID."""
        with tempfile.TemporaryDirectory() as tmp:
            orig_dir = os.getcwd()
            os.chdir(tmp)
            try:
                checker.NOTES_FILE = "test_notes.json"

                checker.add_note("Note 1")
                checker.add_note("Note 2")
                checker.add_note("Note 3")

                result = checker.delete_note(2)
                assert result is True

                notes = checker.load_notes()
                assert len(notes) == 2
                assert notes[0]["id"] == 1
                assert notes[1]["id"] == 3
            finally:
                os.chdir(orig_dir)
                checker.NOTES_FILE = "notes.json"

    def test_delete_nonexistent_returns_false(self):
        """delete_note should return False for non-existent ID."""
        with tempfile.TemporaryDirectory() as tmp:
            orig_dir = os.getcwd()
            os.chdir(tmp)
            try:
                checker.NOTES_FILE = "test_notes.json"

                result = checker.delete_note(999)
                assert result is False
            finally:
                os.chdir(orig_dir)
                checker.NOTES_FILE = "notes.json"


class TestGetOverview:
    """Tests for the overview/summary function."""

    def test_get_overview_structure(self):
        """get_overview should return expected structure."""
        overview = checker.get_overview()

        assert "per_language" in overview
        assert "levels" in overview
        assert set(overview["per_language"].keys()) == {"python", "c", "java"}

        for lang in ["python", "c", "java"]:
            info = overview["per_language"][lang]
            assert "passed_count" in info
            assert "total_trials" in info
            assert "current_level" in info
            assert "max_level" in info


class TestSolutionPaths:
    """Tests for solution file path generation."""

    def test_python_solution_path(self):
        """Python solution path format."""
        path = checker.solution_path_for("python", 1)
        assert path == os.path.join("solutions", "python", "trial_01.py")

    def test_c_solution_path(self):
        """C solution path format."""
        path = checker.solution_path_for("c", 1)
        assert path == os.path.join("solutions", "c", "trial_01.c")

    def test_java_solution_path(self):
        """Java solution path format (class name)."""
        path = checker.solution_path_for("java", 1)
        assert path == os.path.join("solutions", "java", "Trial01.java")

    def test_java_class_name_format(self):
        """Java class name should be TrialXX with zero-padded number."""
        assert checker.java_class_name(1) == "Trial01"
        assert checker.java_class_name(10) == "Trial10"
        assert checker.java_class_name(22) == "Trial22"


class TestBuildRunCommand:
    """Tests for build_run_command (integration-style)."""

    def test_python_command_uses_correct_interpreter(self):
        """Python command should use sys.executable."""
        with tempfile.TemporaryDirectory() as tmp:
            # Create a dummy solution file
            sol_path = os.path.join(tmp, "trial_01.py")
            with open(sol_path, "w") as f:
                f.write("print('hello')")

            cmd, error = checker.build_run_command("python", 1, sol_path, tmp)
            assert error is None
            assert cmd[0] == sys.executable
            assert cmd[1] == sol_path

    @pytest.mark.skipif(not shutil.which("gcc"), reason="gcc not available")
    def test_c_command_compiles(self):
        """C command should compile and return executable."""
        with tempfile.TemporaryDirectory() as tmp:
            sol_path = os.path.join(tmp, "trial_01.c")
            with open(sol_path, "w") as f:
                f.write("int main() { return 0; }")

            cmd, error = checker.build_run_command("c", 1, sol_path, tmp)
            assert error is None
            assert len(cmd) == 1
            # On Windows, executable has .exe extension; check with platform-appropriate path
            exe_path = cmd[0]
            if sys.platform == "win32" and not exe_path.endswith(".exe"):
                exe_path += ".exe"
            assert os.path.exists(exe_path), f"Executable not found at {exe_path}"

    @pytest.mark.skipif(not shutil.which("gcc"), reason="gcc not available")
    def test_c_compile_error_returns_message(self):
        """C compile error should return error message."""
        with tempfile.TemporaryDirectory() as tmp:
            sol_path = os.path.join(tmp, "trial_01.c")
            with open(sol_path, "w") as f:
                f.write("int main() { return 0 }")  # missing semicolon

            cmd, error = checker.build_run_command("c", 1, sol_path, tmp)
            assert cmd is None
            assert error is not None
            assert "Compile error" in error

    @pytest.mark.skipif(not (shutil.which("javac") and shutil.which("java")), reason="Java toolchain not available")
    def test_java_command_compiles(self):
        """Java command should compile and return java command."""
        with tempfile.TemporaryDirectory() as tmp:
            sol_path = os.path.join(tmp, "Trial01.java")
            with open(sol_path, "w") as f:
                f.write("public class Trial01 { public static void main(String[] args) {} }")

            cmd, error = checker.build_run_command("java", 1, sol_path, tmp)
            assert error is None
            # Java command may be "java" or full path depending on platform
            assert cmd[0].endswith("java") or cmd[0].endswith("java.EXE")
            assert "-cp" in cmd
            assert "Trial01" in cmd


if __name__ == "__main__":
    pytest.main([__file__, "-v"])