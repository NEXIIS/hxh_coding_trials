# HxH Coding Trials

## Setup

```
pip install pywebview
python3 gui/main.py
```

Or use the terminal version — same engine, same data files, always kept in
sync:
```
python3 checker.py --check-setup
python3 checker.py --lang python --trial 3
python3 checker.py --progress
python3 checker.py --about
python3 checker.py --notes
```

## Levels, and why you can't skip ahead

Trials are grouped into 10 levels (see Roadmap below). Passing the trials
in a level completes it; completing all defined levels finishes the
curriculum. **Level is the single numbering system** for progress —
trial titles used to also carry an in-story "Nth Phase" label, but that
numbering didn't actually match the Level number (it started one behind,
then skipped a number entirely at Level 8), so it was dropped rather than
patched into alignment. The flavor names (`"The Gatekeeper's Riddle"`,
`"The Impostor Test"`) stay; the competing number doesn't.

**Locking is real, not cosmetic.** Each trial only unlocks once the trial
immediately before it *in play order* has been passed *for that specific
language* — Python, C, and Java track progress independently, so
finishing Python's Trial 4 doesn't unlock C's Trial 4. "Play order" is
deliberately not the same thing as trial number: `ordered_trial_sequence()`
in `checker.py` builds it from the Level list, since trials don't have to
be inserted in numeric order (Trials 20-22 were added later, inside Level
5, numbered higher than Trials 7-19 even though those are actually played
right after them). This is enforced inside the engine itself
(`is_unlocked()`), which both interfaces call before running anything —
not a UI restriction you could route around from the terminal.

Found and fixed when Trials 20-22 were added: the first version of
`is_unlocked()` computed the prerequisite as `trial_num - 1`, which is
only correct when trial numbers happen to match play order. That broke
two ways at once — Trial 20 looked locked (it was checking whether Trial
19, the Capstone, had been passed, instead of Trial 6) and, naively
patched, Trial 7 would have unlocked right after Trial 6 instead of
waiting for all four of Level 5's trials. The same wrong assumption had
separately crept into three other spots that each build their own
"locked" message — the GUI's lock-icon display logic and two error
strings, one per interface. All four now read from the same
`ordered_trial_sequence()` / `previous_trial_in_sequence()` source of
truth instead of recomputing it. Confirmed directly: a fresh-progress
attempt at Trial 7 via the CLI is rejected with "Trial 7 is locked -- pass
Trial 22 in python first," and a full 22-trial, 3-language real
run-through confirms every trial unlocks exactly one at a time, in the
correct order, with the Level 5 level-up firing only once Trials 6, 20,
21, and 22 are all passed.

In the GUI, a locked trial still shows its lesson (so you can see what's
coming) but the code editor and Run button are disabled, with a banner
explaining why.

## Level up

Finishing every trial in a level triggers a level-up — a modal in the GUI,
a `*** LEVEL UP ***` line in the terminal. Multi-trial levels (like
Conditionals, Trials 4+5) only trigger it once *all* their trials are
passed, not the first one.

## Notes (sticky notes for later)

A dedicated Notes tab in the GUI (`--notes` / `--add-note "text"` in the
terminal) for jotting down anything you want to come back and study
properly rather than derail the trial you're on. Persisted in `notes.json`,
same atomic-write safety as progress -- plus a small file lock protecting
both files from a genuine race: running the terminal and the GUI at the
same time and hitting Run/Add Note in both within the same instant could
previously make one silently overwrite the other's save. Confirmed and
fixed this session; verified with 5 genuinely concurrent writes surviving
correctly where they wouldn't have before.

## About tab

Shows your current level and pass count per language, plus the full
10-level roadmap with your position on it. Terminal equivalent: `--about`.

## Animations

Small, deliberately restrained: progress bars fill smoothly instead of
snapping, a level-up card scales/fades in, failed results give a brief
shake, passed results fade in. Nothing that gets in the way of reading the
actual feedback.

## Level 5: Loops

Trials 6 and 20-22 -- `for`, `while`, nested loops, and `continue`, each
confirmed against the real language reference for all three languages
(see `docs/*-reference-notes.md`):
- **Trial 6** -- a basic counting `for` loop with a running total.
- **Trial 20** -- `while`, for the one case a `for` loop doesn't fit: not
  knowing the count ahead of time. Reads numbers until a sentinel `0`.
- **Trial 21** -- nested loops, building a triangle of asterisks one row
  at a time; the inner loop's bound changes on every pass of the outer
  one.
- **Trial 22** -- `continue`, confirmed from both cppreference and the
  Oracle tutorial to affect only the innermost enclosing loop. Deliberately
  includes a negative multiple of 3 as a test case: C and Java's `%` takes
  the sign of the dividend while Python's doesn't, but since this trial
  only checks *equality to zero* (is it a multiple of 3), that sign
  difference doesn't change the answer here -- confirmed by hand and by
  running all three languages against the same case.

Added after Functions through Capstone (Levels 6-10) already existed,
which is exactly how the `is_unlocked()` bug described above got
introduced, and caught.

## GUI design pass

Three fixes from a design critique:
- **Task vs. lesson hierarchy.** The task (what to actually build) used
  to be plain unboxed text while the lesson below it had a labeled box
  with a toggle -- visually backwards, since the task is the main event
  and the lesson is supporting material. The task now sits in its own box
  with a full gold border and a left accent bar, visibly heavier than the
  lesson's dimmed border.
- **All-caps labels, four of them.** "LESSON", "LEVEL UP", the sidebar
  title, and the level-group headers were all set in tracked-out
  capitals. All four are now normal caps-and-lowercase, restyled
  individually rather than just lowercased in place (the level-up kicker
  in particular moved from a small mono label to a large serif heading,
  since it's a celebration moment, not a status line).
- **No current-level indicator.** The sidebar's trial list had no way to
  tell which level you were actually on without scrolling and checking
  checkmarks by eye. The level you're currently working on (the same
  `current_level` the About tab already computes, so it can't drift from
  it) is now gold-highlighted with a small "current" tag.

Verified with a mock-DOM test (a minimal `document`/`window.pywebview.api`
stand-in driving the real `app.js` in Node, since the sandbox has no
display) -- confirmed the current-level tag lands on the right level and
nowhere else, rather than just eyeballing the CSS.

## Level 6: Functions -- enforced, not just implied

The whole reason this project exists. Correct output alone isn't enough
here: Trials 7-9 also check that you actually wrote and called a real
function, not just computed the answer inline and printed it.

- **Python:** enforced via the real AST -- parses your code properly,
  checks a function is both defined and called. Reliable; not a regex
  guess.
- **C and Java:** a tested regex heuristic (a type keyword before a name
  is what distinguishes a real function/method from `if`/`for`/`while`,
  which don't have one). Documented as a heuristic, not claimed as
  equivalent to Python's check -- less rigorous by nature, not by
  negligence.

If your output is right but no function is detected, the trial doesn't
pass and tells you exactly why, rather than silently letting the shortcut
through -- confirmed across all three trials, all three languages, both
directions (a correct-output no-function attempt correctly fails; the
genuine function-based version correctly passes).

## Level 7: Arrays & Lists

Trials 10-12, each targeting a real, documentation-confirmed cross-language
difference:
- **Trial 10** -- basic indexed access (0-4 works identically across all
  three languages, a deliberately gentle start).
- **Trial 11** -- summing without hardcoding the count: `len()` in Python,
  `sizeof(arr)/sizeof(arr[0])` in C (arrays carry no built-in length),
  `.length` in Java (a field, not a method -- confirmed straight from the
  JLS).
- **Trial 12** -- finding the largest value, function-enforced like Level
  6. Deliberately tests initializing "largest so far" to the array's first
  element rather than 0 -- an all-negative input set is one of the three
  cases specifically to catch the common "started at 0" bug. Confirmed
  this bug gets caught: ran the naive version through in all three
  languages and it failed exactly that case, then confirmed the fix
  passes, then confirmed a correct-output no-function bypass still fails.

## Level 8: Strings

Trials 13-15, the richest cross-language gap in the whole curriculum --
C has no built-in string type at all, just null-terminated char arrays.
- **Trial 13** -- length: `len()` vs Java's `.length()` (a method, the
  exact opposite of arrays' `.length` field) vs C's `strlen()`.
- **Trial 14** -- the classic `==` vs content-equality trap, and it's not
  theoretical: empirically confirmed in both C and Java that comparing
  two separately-read strings with `==` reliably produces wrong output
  (not just "technically incorrect but happens to work"), so the existing
  checker catches it as a genuine failure with zero extra engineering.
- **Trial 15** -- character counting, function-enforced.

## Level 9: Mixed Review & Level 10: Capstone

No major new syntax -- these two levels are almost entirely synthesis,
which is deliberately the point: the curriculum had no spaced repetition
until now. Trial 17 introduces the one genuinely new piece, combining two
conditions with `and`/`&&`, taught directly since it hadn't come up yet.
Trial 19 (the Capstone) combines strings, arrays, loops, conditionals, and
a function-enforced check into one program, with multi-line exact-output
matching. All 22 trials, all 3 languages, confirmed passing end to end --
including a full real run-through in play order confirming every unlock
and every level-up fires at exactly the right trial.

## Teach, then test

Every trial leads with a **lesson** — the concept explained, with a syntax
example different from the trial's actual answer — before the challenge.
Per-language: pick C instead of Python and you get C's real syntax, not a
generic explanation.

## Feedback details

- Multi-case trials show exactly which case failed, with the input,
  expected output, and what you actually got.
- Catches capitalization and spacing slips by name. This is plain string
  comparison, not a real code reviewer — it won't explain *why* your logic
  is wrong, just *what* doesn't match.

## Where the content comes from

Checked against real language references, not memory alone: Python's
official tutorial, cppreference.com plus the C99/C11 standard for C, and
the official Oracle Java Tutorials plus the JLS for Java. See
`docs/*-reference-notes.md` for specifics, including a confirmed
cross-language finding: C and Java's `%` takes the sign of the *dividend*
(`-3 % 2` is `-1`), unlike Python's, which is always non-negative for a
positive divisor (`-3 % 2` is `1`). Trials 20-22 added a second one:
`continue` is confirmed (from cppreference and the Oracle tutorial) to
affect only the *innermost* enclosing loop in both C and Java, matching
Python's own already-documented behavior.

## Roadmap (10 levels, ~30-50 trials total, built in batches)

| Level | Name | Status |
|---|---|---|
| 1 | Output | done (Trial 1) |
| 2 | Variables & Arithmetic | done (Trial 2) |
| 3 | Input | done (Trial 3) |
| 4 | Conditionals | done (Trials 4-5) |
| 5 | Loops | done (Trials 6, 20-22) |
| 6 | Functions | done (Trials 7-9) -- enforced, see above |
| 7 | Arrays & Lists | done (Trials 10-12) |
| 8 | Strings | done (Trials 13-15) |
| 9 | Mixed Review | done (Trials 16-18) |
| 10 | Capstone | done (Trial 19) |

All 10 levels now have real content -- the curriculum planned from the
start is complete, and Loops (Level 5) has since grown from 1 trial to 4.
Any future trials (a fourth Git track, etc.) would be genuine additions to
what's here, not filling in gaps.

## Project layout

```
checker.py     <- CLI + shared engine: trials, levels, locking, notes, progress
solutions/     <- your code, one file per trial per language
progress.json, notes.json  <- generated automatically as you use it
docs/          <- reference notes verified against official language docs
gui/
  main.py             <- launches the window
  api.py              <- bridges the window's JS to checker.py
  index.html / style.css / app.js  <- the interface itself
```

## What's still not built

- A true zero-experience primer before Trial 1
- Git/GitHub as a fourth track -- parked per earlier discussion
# CI trigger
