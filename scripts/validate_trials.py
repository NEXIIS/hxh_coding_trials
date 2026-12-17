#!/usr/bin/env python3
"""Validate all trial definitions."""

import os
import sys


def main() -> None:
    # Add project root to path
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

    import checker

    for lang in ["python", "c", "java"]:
        for trial_num in sorted(checker.TRIALS.keys()):
            trial = checker.TRIALS[trial_num]
            assert "cases" in trial, f"Trial {trial_num} missing 'cases'"
            assert len(trial["cases"]) > 0, f"Trial {trial_num} has no cases"
            for case in trial["cases"]:
                assert "stdin" in case, f"Case missing 'stdin' in trial {trial_num}"
                assert "expected" in case, f"Case missing 'expected' in trial {trial_num}"
    print("All trial definitions valid")


if __name__ == "__main__":
    main()