# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.2.0] - 2026-12-19

### Added

- **Personalized Documentation** (`gui/src/components/AboutPanel.tsx`)
  - Language switcher button to toggle between Python, C, and Java documentation
  - Progressive documentation unlocking: docs for each concept unlock when the corresponding level is reached (Level 0-10)
  - Per-language documentation covering printing, variables, input, conditionals, loops, functions, arrays/lists, strings, and capstone topics

- **Enhanced Ranking System** (`engine/core.py`, `engine/repositories.py`)
  - New `get_rank(xp, current_level)` function with level-aware tiered progression
  - Rank tiers now tied to curriculum progress:
    - **Level 0 (Primer):** Applicant → Novice → Initiate
    - **Levels 1-2:** Initiate → Trainee → Aspirant
    - **Levels 3-4:** Aspirant → Candidate → Examinee
    - **Levels 5-6:** Examinee → Examinee+ → Hunter
    - **Levels 7-8:** Hunter → Hunter+ → Pro Hunter
    - **Levels 9-10:** Pro Hunter → Pro Hunter+ → Grandmaster
  - `get_user_rank(xp, current_level)` and `refresh_user_rank()` updated to use level-aware ranking
  - Legacy `get_rank_legacy(xp)` preserved for backward compatibility

- **Immediate Logout** (`gui/src/utils/state.ts`)
  - Logout now immediately shows the authentication modal (`showAuthModal: true`)
  - No longer requires clicking a trial to trigger auth state reset

- **About Page Auto-Refresh** (`gui/src/components/CodeEditor.tsx`)
  - `refreshProgress()` now also calls `get_overview_db()` / `get_overview()` to update the overview state
  - About panel updates immediately when trials are passed, without requiring tab switch

### Fixed

- **Lesson/Hint Display Inversion** (`gui/src/components/CodeEditor.tsx`)
  - Lesson now displays by default (expanded) as the primary teaching content
  - Hint is now an optional collapsible `<details>` element labeled "💡 Hint"
  - Added `showLessonExpanded` state (default: `true`) that resets on trial change
  - Hide/Show toggle button for lesson content

- **Stale Success Message** (`gui/src/utils/state.ts`)
  - Already fixed: `setSelectedTrial()` clears `lastResult` and `error` on trial switch

- **DB Response Double-Wrapping** (`gui/src/hooks/useInitialization.ts`, `gui/src/components/TrialList.tsx`)
  - Fixed unwrapping of double-wrapped DB API responses: `{ok: true, data: {ok: true, ...}}`
  - Added `unwrapDbResponse()` calls with proper TypeScript generics

- **`checker.py --about` KeyError** (`checker.py`)
  - Fixed `KeyError: 'trial_count'` by using `len(lvl.get("trials", []))` instead

### Changed

- **Solution file** (`solutions/python/trial_100.py`)
  - Added missing newline at end of file

### Dependencies

- **Java Toolchain** - Eclipse Temurin JDK 21 now supported (installed separately via winget/scoop)
  - Java tests now pass when `javac` and `java` are in PATH
  - Fixed test skip condition for `test_java_command_compiles`

## [1.1.0] - 2026-11-26

### Added

- Level 0 Primer (Trials 100-104) for absolute beginners
- Nen type onboarding (Enhancer, Transmuter, Emitter, Conjurer, Manipulator, Specialist)
- GUI authentication with database-backed progress
- Multi-language progress tracking (Python, C, Java)
- Achievement system
- Daily streak tracking with bonus XP
- Notes panel with local storage

### Fixed

- Trial locking enforcement per language
- Function checking for Level 6+ trials
- Progress bar rendering

## [1.0.0] - 2026-11-01

### Added

- Initial release: 27 trials across 10 levels
- CLI interface (`checker.py`)
- TOML-based trial definitions
- Cross-platform C compilation (gcc/MSVC)
- Python execution
- Progress tracking (file-based `progress.json`)
- Notes system
- Basic rank system (XP-based)

---

For detailed commit history, see `git log --oneline`.