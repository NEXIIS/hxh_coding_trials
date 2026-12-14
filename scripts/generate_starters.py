#!/usr/bin/env python3
"""
Generate starter solution files from templates.

Usage:
    python3 scripts/generate_starters.py --trial 23 --title "New Trial" --narrative "Description"
    python3 scripts/generate_starters.py --all-missing  # create starters for any trial without a solution file
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import checker


def generate_starter(lang, trial_num, title, narrative):
    """Generate a starter file for a specific language and trial."""
    template_path = os.path.join("templates", checker.LANG_DIR[lang], "starter." + checker.LANG_EXT[lang])
    solution_path = checker.solution_path_for(lang, trial_num)

    if not os.path.exists(template_path):
        print(f"Template not found: {template_path}")
        return False

    if os.path.exists(solution_path):
        print(f"Already exists: {solution_path}")
        return False

    with open(template_path, "r", encoding="utf-8") as f:
        template = f.read()

    # Use replace to avoid format string issues with braces in narrative
    content = template.replace("{trial_num}", str(trial_num))
    content = content.replace("{trial_num:02d}", f"{trial_num:02d}")
    content = content.replace("{title}", title)
    content = content.replace("{narrative}", narrative)

    os.makedirs(os.path.dirname(solution_path), exist_ok=True)
    with open(solution_path, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"Created: {solution_path}")
    return True


def main():
    parser = argparse.ArgumentParser(description="Generate starter solution files")
    parser.add_argument("--trial", type=int, help="Trial number to generate")
    parser.add_argument("--title", help="Trial title (required with --trial)")
    parser.add_argument("--narrative", help="Trial narrative (required with --trial)")
    parser.add_argument("--all-missing", action="store_true", help="Generate starters for all trials missing solution files")
    parser.add_argument("--lang", choices=["python", "c", "java"], help="Specific language (default: all)")

    args = parser.parse_args()

    if args.all_missing:
        # Generate for all trials that don't have solution files
        langs = [args.lang] if args.lang else ["python", "c", "java"]
        for trial_num, trial in sorted(checker.TRIALS.items()):
            for lang in langs:
                path = checker.solution_path_for(lang, trial_num)
                if not os.path.exists(path):
                    generate_starter(lang, trial_num, trial["title"], trial["narrative"])
        return

    if args.trial is None:
        parser.error("--trial is required (or use --all-missing)")

    if args.title is None or args.narrative is None:
        parser.error("--title and --narrative are required with --trial")

    langs = [args.lang] if args.lang else ["python", "c", "java"]
    for lang in langs:
        generate_starter(lang, args.trial, args.title, args.narrative)


if __name__ == "__main__":
    main()