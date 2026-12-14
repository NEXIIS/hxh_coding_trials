"""
Trial loader - reads data-driven trial definitions from TOML files.
"""

from pathlib import Path
from typing import Any

# tomllib is in stdlib since Python 3.11
try:
    import tomllib  # type: ignore[attr-defined]
except ImportError:
    import tomli as tomllib  # type: ignore[no-redef,attr-defined]


# Trial type constants (must match checker.py's TrialType class)
class TrialType:
    OUTPUT = "output"
    VARIABLES = "variables"
    INPUT = "input"
    CONDITIONALS = "conditionals"
    LOOPS = "loops"
    FUNCTIONS = "functions"
    ARRAYS = "arrays"
    STRINGS = "strings"
    CAPSTONE = "capstone"

    @classmethod
    def all(cls):
        return [
            cls.OUTPUT, cls.VARIABLES, cls.INPUT, cls.CONDITIONALS,
            cls.LOOPS, cls.FUNCTIONS, cls.ARRAYS, cls.STRINGS, cls.CAPSTONE
        ]


def _trials_root() -> Path:
    """Get the trials directory root."""
    # Check current directory first (when running from project root)
    cwd = Path.cwd()
    if (cwd / "trials").exists():
        return cwd / "trials"
    # Check relative to this file (when imported as module)
    here = Path(__file__).parent.parent
    if (here / "trials").exists():
        return here / "trials"
    # Fallback
    return Path("trials")


def _load_raw_trial(trial_num: int) -> dict[str, Any] | None:
    """Load a single trial from its TOML file (raw format)."""
    root = _trials_root()
    for level_dir in sorted(root.iterdir()):
        if not level_dir.is_dir():
            continue
        trial_file = level_dir / f"trial_{trial_num:03d}.toml"
        if trial_file.exists():
            with open(trial_file, "rb") as f:
                data: dict[str, Any] = tomllib.load(f)  # type: ignore[return-value]
                return data
    return None


def load_trial(trial_num: int) -> dict[str, Any] | None:
    """Load a single trial from its TOML file (flattened to legacy format)."""
    data = _load_raw_trial(trial_num)
    if not data:
        return None
    return {
        "title": data["metadata"]["title"],
        "narrative": data["narrative"]["text"],
        "lesson": data["lesson"],
        "cases": data.get("cases", []),
        "trial_type": data["metadata"].get("trial_type", "unknown"),
        "requires_function": data["metadata"].get("requires_function", False),
    }


def load_all_trials() -> dict[int, dict[str, Any]]:
    """Load all trials from TOML files, keyed by trial number.
    Flattens the TOML structure to match the legacy checker.py format.
    """
    trials: dict[int, dict[str, Any]] = {}
    root = _trials_root()
    for level_dir in sorted(root.iterdir()):
        if not level_dir.is_dir():
            continue
        for trial_file in sorted(level_dir.glob("trial_*.toml")):
            with open(trial_file, "rb") as f:
                data = tomllib.load(f)
                trial_num = data["metadata"]["trial_num"]
                # Flatten to legacy format
                flat: dict[str, Any] = {
                    "title": data["metadata"]["title"],
                    "narrative": data["narrative"]["text"],
                    "lesson": data["lesson"],
                    "cases": data.get("cases", []),
                    "trial_type": data["metadata"].get("trial_type", "unknown"),
                    "requires_function": data["metadata"].get("requires_function", False),
                }
                trials[trial_num] = flat
    return trials


def load_levels() -> dict[int, dict[str, Any]]:
    """Load level definitions from trial metadata."""
    # Load raw TOML to get level info
    root = _trials_root()
    levels: dict[int, dict[str, Any]] = {}
    for level_dir in sorted(root.iterdir()):
        if not level_dir.is_dir():
            continue
        for trial_file in sorted(level_dir.glob("trial_*.toml")):
            with open(trial_file, "rb") as f:
                data = tomllib.load(f)
                trial_num = data["metadata"]["trial_num"]
                level_num = data["metadata"]["level"]
                if level_num not in levels:
                    levels[level_num] = {"name": "", "trials": []}
                # Get level name from first trial in level
                if not levels[level_num]["name"]:
                    levels[level_num]["name"] = data["metadata"].get("level_name", f"Level {level_num}")
                levels[level_num]["trials"].append(trial_num)  # type: ignore[attr-defined]
    # Sort trials within each level
    for level in levels.values():
        level["trials"].sort()  # type: ignore[attr-defined]
    return levels


def get_trial_type(trial_num: int) -> str | None:
    """Get the trial type for a given trial number."""
    data = _load_raw_trial(trial_num)
    if data:
        metadata = data.get("metadata", {})
        val = metadata.get("trial_type")
        return val if isinstance(val, str) else None
    return None


def get_validation_hint(lang: str, trial_num: int) -> str:
    """Get a language-specific validation hint for a trial."""
    data = _load_raw_trial(trial_num)
    if not data:
        return ""
    hints = data.get("validation_hints", {})
    return hints.get(lang, "")  # type: ignore[no-any-return]