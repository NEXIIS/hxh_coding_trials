# HxH Coding Trials

A structured, narrative-driven curriculum for learning programming fundamentals through the Hunter × Hunter universe. Progress through 10 levels (27 trials) across Python, C, and Java — each trial unlocks only after passing the previous one, per language.

## Quick Start

### Option 1: Terminal (CLI) — Works Everywhere
```bash
# 1. Clone and enter
git clone https://github.com/NEXIIS/hxh_coding_trials
cd hxh_coding_trials

# 2. Verify Python 3.8+ is installed
python3 --version

# 3. Run setup check
python3 checker.py --check-setup

# 4. Start your first trial
python3 checker.py --lang python --trial 100
```

**No dependencies. No pip install. Just Python.**

### Option 2: GUI (Desktop App) — Cross-Platform

| Platform | Backend | Install Command |
|----------|---------|-----------------|
| **Windows 10/11** | WebView2 (Edge) | `pip install pywebview` |
| **macOS** | WebKit (WKWebView) | `pip install pywebview` |
| **Linux** | GTK WebKit | `pip install pywebview` + system package |

**Linux only:** Install the WebKit GTK system dependency first:
```bash
# Ubuntu/Debian
sudo apt install python3-gi gir1.2-webkit2-4.0

# Fedora
sudo dnf install python3-gobject webkit2gtk4.0

# Arch
sudo pacman -S webkit2gtk
```

Then install and run:
```bash
pip install pywebview
python3 gui/main.py
```

**Development mode** (hot reload for frontend changes):
```bash
cd gui && npm install && npm run dev
# In another terminal:
python3 gui/main.py
```

---

## How It Works

### The Locking System
- **Trials unlock sequentially** — Trial *N+1* only unlocks after Trial *N* passes *in the same language*
- **Three independent tracks** — Python, C, and Java progress separately
- **Play order ≠ trial number** — Trials are ordered by Level, not number (e.g., Trials 20–22 sit inside Level 5 despite higher numbers)
- **Enforced in the engine** — Not a UI restriction; `is_unlocked()` is called before every run

### Level Structure
| Level | Name | Trials | Status |
|-------|------|--------|--------|
| **0** | **Primer (Zero-Experience)** | **100–104** | ✅ **New** |
| 1 | Output | 1 | ✅ |
| 2 | Variables & Arithmetic | 2 | ✅ |
| 3 | Input | 3 | ✅ |
| 4 | Conditionals | 4–5 | ✅ |
| 5 | Loops | 6, 20–22 | ✅ |
| 6 | Functions | 7–9 | ✅ (enforced) |
| 7 | Arrays & Lists | 10–12 | ✅ |
| 8 | Strings | 13–15 | ✅ |
| 9 | Mixed Review | 16–18 | ✅ |
| 10 | Capstone | 19 | ✅ |

**Level 0 (Primer)** is new: 5 trials teaching output, variables, input, debugging, and comments — designed for absolute beginners with no prior coding experience.

### Teach, Then Test
Every trial leads with a **lesson** — concept explanation, syntax breakdown, correct/incorrect examples, common mistakes table, and "why this matters" motivation — before the challenge. Per-language: pick C and you get C's real syntax, not a generic explanation.

**Lesson display:** The lesson shows by default (expanded). A collapsible "💡 Hint" section is available separately for when you're stuck.

### Personalized Documentation
The About panel includes **language-specific documentation** that unlocks progressively with your level:
- Switch between Python, C, and Java docs with one click
- Content unlocks as you advance (Level 0 → Level 10)
- Covers printing, variables, input, conditionals, loops, functions, arrays/lists, strings, and capstone topics

### Function Enforcement (Level 6+)
Correct output alone isn't enough — you must actually define and call a function:
- **Python:** AST-based check (reliable)
- **C & Java:** Regex heuristic (documented as such, not claimed equivalent)

---

## CLI Commands

```bash
# Check your environment
python3 checker.py --check-setup

# Run a trial (creates solution file if missing)
python3 checker.py --lang python --trial 100

# View progress (with visual Level 0 primer bar)
python3 checker.py --progress

# View roadmap + current level per language
python3 checker.py --about

# Manage notes
python3 checker.py --notes
python3 checker.py --add-note "Remember: C strings are null-terminated"
```

---

## Project Layout

```
checker.py              ← CLI + shared engine (trials, levels, locking, progress)
solutions/              ← Your code: solutions/{python,c,java}/trial_XX.{py,c,java}
progress.json           ← Generated automatically (per-language trial completion)
notes.json              ← Generated automatically (your sticky notes)
docs/                   ← Language reference notes verified against official docs
trials/                 ← Trial definitions (TOML: narrative, lesson, cases, hints)
gui/
  main.py               ← Launches the pywebview window
  api.py                ← Bridges JS frontend to checker.py engine
  index.html            ← Frontend entry (React + Vite)
  style.css / app.js    ← Interface styles & logic
  package.json          ← npm scripts: dev, build, preview
```

---

## Cross-Platform Notes

| Feature | Windows | macOS | Linux |
|---------|---------|-------|-------|
| **CLI (checker.py)** | ✅ Full support | ✅ Full support | ✅ Full support |
| **GUI (pywebview)** | ✅ WebView2 (built-in) | ✅ WKWebView (built-in) | ⚠️ Needs `webkit2gtk` pkg |
| **C compilation** | ✅ MSVC / MinGW | ✅ clang | ✅ gcc |
| **Java compilation** | ✅ javac | ✅ javac | ✅ javac |

**Linux GUI troubleshooting:**
- "No module named 'gi'" → `sudo apt install python3-gi`
- "WebKit not found" → Install `webkit2gtk` per table above
- Wayland: `export WEBKIT_DISABLE_DMABUF_RENDERER=1` if window stays blank

---

## Verified Against Real Language References

- **Python:** Official tutorial, docs.python.org
- **C:** cppreference.com, C99/C11 standard
- **Java:** Oracle Java Tutorials, JLS (Java Language Specification)

Notable cross-language findings documented in `docs/*-reference-notes.md`:
- Modulo sign behavior: C/Java `%` follows dividend sign; Python always non-negative for positive divisor
- `continue` affects only innermost loop in all three languages
- C has no string type — `char*` + `strlen`/`strcmp`; Java `String` vs `==` trap; Python `len()` vs `.length()`/`.length` inconsistency

---

## What's Still Not Built

- Git/GitHub as a fourth track — parked per earlier discussion
- Web deployment (pywebview is desktop-only)

---

## License

MIT — use freely for learning, teaching, or forking into your own curriculum.