/** About panel with stats, roadmap, and documentation */

import { useEffect, useState } from 'react';
import { store } from '../utils/state';
import { callApi } from '../utils/api';
import type { Overview, CheckSetupResult, Language } from '../types';

export function AboutPanel(): JSX.Element {
  const [overview, setOverview] = useState<Overview | null>(store.getState().overview);
  const [setup, setSetup] = useState<CheckSetupResult | null>(store.getState().setup);
  const [currentTab, setCurrentTab] = useState(store.getState().currentTab);
  const [authToken, setAuthToken] = useState(store.getState().authToken);
  const [selectedLang, setSelectedLang] = useState<Language['key']>(store.getState().selectedLang);

  useEffect(() => {
    const unsubscribe = store.subscribe(state => {
      setOverview(state.overview);
      setSetup(state.setup);
      setCurrentTab(state.currentTab);
      setAuthToken(state.authToken);
      setSelectedLang(state.selectedLang);
    });
    return unsubscribe;
  }, []);

  // Always render but only show content when active
  // This prevents the background color bug when switching tabs
  if (currentTab !== 'about') {
    return <div id="about-tab" style={{ display: 'none' }} />;
  }

  return (
    <div id="about-tab">
      <div className="about-section">
        <h3 style={{ color: 'var(--gold)', marginBottom: '16px', fontWeight: 'normal' }}>Toolchain Status</h3>
        <div style={{ display: 'flex', gap: '16px', marginBottom: '24px', flexWrap: 'wrap' }}>
          {setup && [
            { key: 'python', label: 'Python', available: setup.python },
            { key: 'c', label: 'C (gcc)', available: setup.c },
            { key: 'java', label: 'Java (javac)', available: setup.java }
          ].map(t => (
            <div key={t.key} className="about-lang-block">
              <div className="about-lang-name">{t.label}</div>
              <div className="about-lang-stat">
                Status: <span style={{ color: t.available ? 'var(--green)' : 'var(--red)' }}>
                  {t.available ? 'Available' : 'Not found'}
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="about-section">
        <h3 style={{ color: 'var(--gold)', marginBottom: '16px', fontWeight: 'normal' }}>Progress Overview</h3>
        {overview && (
          <div style={{ display: 'flex', gap: '16px', marginBottom: '24px', flexWrap: 'wrap' }}>
            {(['python', 'c', 'java'] as const).map(lang => {
              const info = overview.per_language[lang] || { passed_count: 0, total_trials: 0, current_level: 0, max_level: 0 };
              return (
                <div key={lang} className="about-lang-block">
                  <div className="about-lang-name">{lang.toUpperCase()}</div>
                  <div className="about-lang-stat">Passed: {info.passed_count} / {info.total_trials}</div>
                  <div className="about-lang-stat">Current Level: {info.current_level} / {info.max_level}</div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      <div className="about-section">
        <h3 style={{ color: 'var(--gold)', marginBottom: '16px', fontWeight: 'normal' }}>Level Roadmap</h3>
        {overview && (
          <div>
            {overview.levels.map(l => (
              <div key={l.level} className="about-roadmap-item">
                <span>Level {l.level}: {l.name}</span>
                <span>
                  {(['python', 'c', 'java'] as const).map(lang =>
                    l.complete[lang] ? ' \u2713' : ' \u2717'
                  ).join(' ')}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="about-section">
        <h3 style={{ color: 'var(--gold)', marginBottom: '16px', fontWeight: 'normal' }}>Account</h3>
        <div style={{ marginBottom: '16px' }}>
          <span style={{ fontWeight: 'bold' }}>
            Status: {authToken ? 'Connected (Database)' : 'Local Only (File-based)'}
          </span>
        </div>
        <p style={{ color: 'var(--muted)', fontSize: '13px', lineHeight: '1.5' }}>
          {authToken
            ? 'Your progress is saved to your personal database account. Log in on any device to continue where you left off.'
            : 'Using local file storage. Register an account to enable cloud sync and multi-device progress.'}
        </p>
      </div>

      <div className="about-section">
        <h3 style={{ color: 'var(--gold)', marginBottom: '16px', fontWeight: 'normal' }}>Language Documentation</h3>
        <p style={{ color: 'var(--muted)', fontSize: '13px', marginBottom: '16px' }}>
          {overview ? (
            <>
              Showing docs for <strong>{selectedLang}</strong> (Level {overview.per_language[selectedLang]?.current_level || 0}).
              <br />
              Progress: {overview.per_language[selectedLang]?.passed_count || 0}/{overview.per_language[selectedLang]?.total_trials || 0} trials passed.
              <br />
              <button
                onClick={() => setSelectedLang(l => l === 'python' ? 'c' : l === 'c' ? 'java' : 'python')}
                style={{
                  marginTop: '8px',
                  background: 'var(--gold)',
                  color: '#1a1305',
                  border: 'none',
                  padding: '6px 12px',
                  borderRadius: '4px',
                  fontFamily: 'var(--font-mono)',
                  fontSize: '11px',
                  cursor: 'pointer'
                }}
              >
                Switch to {selectedLang === 'python' ? 'C' : selectedLang === 'c' ? 'Java' : 'Python'}
              </button>
            </>
          ) : (
            'Log in to see personalized documentation based on your progress.'
          )}
        </p>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {overview && renderPersonalizedDocs(selectedLang, overview)}
        </div>
      </div>

      <div className="about-section">
        <h3 style={{ color: 'var(--gold)', marginBottom: '16px', fontWeight: 'normal' }}>About HxH Coding Trials</h3>
        <div style={{ color: 'var(--text)', lineHeight: '1.7', fontSize: '13px' }}>
          <p style={{ marginBottom: '12px' }}>
            <strong>Hunter Exam \u2013 Coding Trials</strong> is a gamified programming curriculum inspired by
            <em>Hunter \u00d7 Hunter</em>. Progress through 10 levels (plus Level 0 onboarding) across
            three languages: Python, C, and Java.
          </p>
          <p style={{ marginBottom: '12px' }}>
            <strong>Core Concepts:</strong>
          </p>
          <ul style={{ marginBottom: '12px', paddingLeft: '20px', color: 'var(--muted)' }}>
            <li><strong>Trials:</strong> Small coding challenges with automated verification</li>
            <li><strong>Locking System:</strong> Trials unlock in sequence (not by number) \u2014 complete prerequisites first</li>
            <li><strong>XP & Ranks:</strong> Earn XP for passing trials. Ranks are now <strong>level-aware</strong> \u2014 progression tied to both XP milestones and curriculum level:
              <ul style={{ marginTop: '8px', paddingLeft: '20px', color: 'var(--muted)', fontSize: '12px' }}>
                <li>Level 0: Applicant \u2192 Novice \u2192 Initiate</li>
                <li>Levels 1-2: Initiate \u2192 Trainee \u2192 Aspirant</li>
                <li>Levels 3-4: Aspirant \u2192 Candidate \u2192 Examinee</li>
                <li>Levels 5-6: Examinee \u2192 Examinee+ \u2192 Hunter</li>
                <li>Levels 7-8: Hunter \u2192 Hunter+ \u2192 Pro Hunter</li>
                <li>Levels 9-10: Pro Hunter \u2192 Pro Hunter+ \u2192 Grandmaster</li>
              </ul>
            </li>
            <li><strong>Streaks:</strong> Daily coding streaks grant bonus XP</li>
            <li><strong>Achievements:</strong> Unlock for milestones (first trial, level completion, perfect runs, etc.)</li>
          </ul>
          <p style={{ marginBottom: '12px' }}>
            <strong>Trial Types:</strong> OUTPUT (print), VARIABLES, INPUT, CONDITIONALS, LOOPS, FUNCTIONS, ARRAYS, STRINGS, CAPSTONE
          </p>
          <p style={{ marginBottom: '12px' }}>
            <strong>Level Structure:</strong>
          </p>
          <ul style={{ marginBottom: '12px', paddingLeft: '20px', color: 'var(--muted)' }}>
            <li>Level 0: Nen Onboarding (choose type, basics)</li>
            <li>Level 1: Output fundamentals</li>
            <li>Level 2: Variables & assignment</li>
            <li>Level 3: Input handling</li>
            <li>Level 4-5: Conditionals & logic</li>
            <li>Level 6: Functions</li>
            <li>Level 7: Arrays/Lists</li>
            <li>Level 8: Strings</li>
            <li>Level 9: Advanced logic</li>
            <li>Level 10: Capstone project</li>
          </ul>
          <p style={{ color: 'var(--muted)', fontSize: '12px', borderTop: '1px solid var(--border)', paddingTop: '12px' }}>
            Built with React + TypeScript + pywebview (Python backend).
            No secrets or proprietary algorithms \u2014 just standard programming exercises with HxH theming.
          </p>
        </div>
      </div>
    </div>
  );
}

function renderPersonalizedDocs(lang: Language['key'], overview: Overview): JSX.Element {
  const info = overview.per_language[lang] || { passed_count: 0, total_trials: 0, current_level: 0, max_level: 0 };
  const currentLevel = info.current_level;
  const passedCount = info.passed_count;

  // Define docs that unlock per level
  const docsByLevel: Record<Language['key'], Record<number, Array<{ title: string; content: string }>>> = {
    python: {
      0: [
        { title: "Printing", content: "Use `print(...)` to display text. Text goes in quotes: `print(\"Hello\")`" },
        { title: "Variables", content: "Store values with `name = value`. Python infers the type automatically." },
        { title: "Input", content: "Read user input with `input()`. Wrap with `int()` for numbers: `n = int(input())`" },
        { title: "Errors", content: "SyntaxError = code grammar problem. Read the line number and ^ pointer." },
        { title: "Comments", content: "Start a line with `#` for a comment. The computer ignores it entirely." },
      ],
      1: [
        { title: "Printing (Level 1)", content: "`print(\"text\")` \u2014 basic output. No formatting needed for simple text." },
      ],
      2: [
        { title: "Variables & Arithmetic", content: "`a = 15; b = 27; print(a + b)` \u2014 variables hold numbers, `+` adds them." },
      ],
      3: [
        { title: "Input", content: "`n = int(input())` reads a number. `print(n * 2)` doubles it." },
      ],
      4: [
        { title: "Conditionals", content: "`if n % 2 == 0: print(\"Even\") else: print(\"Odd\")` \u2014 `%` is remainder, `==` compares." },
        { title: "Elif Chains", content: "`if score >= 90: ... elif score >= 60: ... else: ...` \u2014 checked top to bottom." },
      ],
      5: [
        { title: "For Loops", content: "`for i in range(1, n+1):` loops 1 to n. `total += i` accumulates a sum." },
        { title: "While Loops", content: "`while n != 0:` runs until condition is false. Read next `n` inside the loop." },
        { title: "Nested Loops", content: "Inner loop runs completely for each outer iteration. Build lines with `line += \"*\"`." },
        { title: "Continue", content: "`continue` skips to next loop iteration. Use to filter values (e.g., multiples of 3)." },
      ],
      6: [
        { title: "Functions", content: "`def square(x): return x * x` \u2014 defines a function. Call with `square(5)` \u2192 25." },
        { title: "Multiple Parameters", content: "`def multiply(a, b): return a * b` \u2014 comma-separated params." },
        { title: "Functions with Loops", content: "Loop inside function, `return` result after. Separates logic from printing." },
      ],
      7: [
        { title: "Lists", content: "`nums = []` then `nums.append(int(input()))` builds a list. Access with `nums[0]`." },
        { title: "List Length", content: "`len(nums)` gives count. Use `for i in range(len(nums)):` or `for x in nums:`." },
        { title: "Finding Max", content: "Start with `largest = nums[0]`, compare each element, update if larger." },
      ],
      8: [
        { title: "String Length", content: "`len(name)` works on strings too. `len(\"Gon\")` \u2192 3." },
        { title: "String Equality", content: "`==` compares content directly: `\"Gon\" == \"Gon\"` is `True`." },
        { title: "Character Counting", content: "Loop `for c in word:` and count matches with `if c == target:`." },
      ],
      9: [
        { title: "Max String by Length", content: "Same pattern as finding max number, but compare `len(name)`." },
        { title: "Password Validation", content: "`len(pw) >= 8 and any('0' <= c <= '9' for c in pw)` \u2014 combine with `and`." },
        { title: "Counting Evens", content: "Loop list, `if n % 2 == 0: count += 1` \u2014 accumulator pattern review." },
      ],
      10: [
        { title: "Capstone: Final Exam", content: "Read name+score pairs into two lists. Print PASS/FAIL per applicant. Function counts scores >= 60." },
      ],
    },
    c: {
      0: [
        { title: "Printing", content: "`printf(\"text\\n\");` \u2014 `\\n` = newline. Every statement ends with `;`." },
        { title: "Variables", content: "`int power = 10;` \u2014 must declare type (`int`, `float`, `char`). Use `%d` in printf." },
        { title: "Input", content: "`int n; scanf(\"%d\", &n);` \u2014 `&n` = address of n (pointer). Required for scanf!" },
        { title: "Errors", content: "Compiler errors show file:line:column. Fix first error, recompile (later ones may be ghosts)." },
        { title: "Comments", content: "`//` for single line, `/* ... */` for multi-line. Cannot nest `/* */`." },
      ],
      1: [
        { title: "Printing (Level 1)", content: "`printf(\"Hunter Exam: Applicant Accepted\\n\");`" },
      ],
      2: [
        { title: "Variables & Arithmetic", content: "`int a = 15, b = 27; printf(\"Sum: %d\\n\", a + b);` \u2014 `%d` for ints." },
      ],
      3: [
        { title: "Input", content: "`int n; scanf(\"%d\", &n); printf(\"Double: %d\\n\", n * 2);`" },
      ],
      4: [
        { title: "Conditionals", content: "`if (n % 2 == 0) { printf(\"Even\\n\"); } else { printf(\"Odd\\n\"); }` \u2014 braces required." },
        { title: "Elif Chains", content: "`if (score >= 90) ... else if (score >= 60) ... else ...` \u2014 same logic." },
      ],
      5: [
        { title: "For Loops", content: "`for (int i = 1; i <= n; i++) { total += i; }` \u2014 three parts: init, condition, step." },
        { title: "While Loops", content: "`while (n != 0) { count++; scanf(\"%d\", &n); }` \u2014 read next inside loop." },
        { title: "Nested Loops", content: "Inner `printf(\"*\");` builds line, outer `printf(\"\\n\");` ends row." },
        { title: "Continue", content: "`if (n % 3 != 0) continue;` skips rest of iteration, re-checks loop condition." },
      ],
      6: [
        { title: "Functions", content: "`int square(int x) { return x * x; }` \u2014 return type required. Call: `square(5)`." },
        { title: "Multiple Parameters", content: "`int multiply(int a, int b) { return a * b; }` \u2014 params have types." },
        { title: "Functions with Loops", content: "Loop inside function, `return total;` at end. Separates logic from I/O." },
      ],
      7: [
        { title: "Arrays", content: "`int nums[5];` fixed size. Fill: `for (int i = 0; i < 5; i++) scanf(\"%d\", &nums[i]);`" },
        { title: "Array Length", content: "`sizeof(nums) / sizeof(nums[0])` computes length. Pass count to functions." },
        { title: "Finding Max", content: "Function takes `int nums[], int count`. Start with `nums[0]`, loop from 1." },
      ],
      8: [
        { title: "String Length", content: "`strlen(s)` from `<string.h>` \u2014 length up to null terminator. Not `sizeof`!" },
        { title: "String Equality", content: "`strcmp(s1, s2) == 0` means equal. Returns 0 on match (not 1!)." },
        { title: "Character Counting", content: "Loop `for (int i = 0; i < strlen(word); i++) if (word[i] == ch) total++;`" },
      ],
      9: [
        { title: "Max String by Length", content: "Array of arrays: `char names[3][50];`. Compare `strlen(names[i])`." },
        { title: "Password Validation", content: "`strlen(pw) >= 8 && has_digit` where `has_digit` checks `'0' <= c <= '9'`." },
        { title: "Counting Evens", content: "Function takes `int nums[], int count`. Loop, `if (nums[i] % 2 == 0) total++;`" },
      ],
      10: [
        { title: "Capstone: Final Exam", content: "Two arrays: `char names[3][50]`, `int scores[3]`. Loop print PASS/FAIL. Function counts scores >= 60." },
      ],
    },
    java: {
      0: [
        { title: "Printing", content: "`System.out.println(\"text\");` \u2014 prints and adds newline automatically." },
        { title: "Variables", content: "`int power = 10;` \u2014 must declare type. Types: `int`, `double`, `String`, `boolean`." },
        { title: "Input", content: "`Scanner sc = new Scanner(System.in); int n = sc.nextInt();` \u2014 Scanner reads input." },
        { title: "Errors", content: "Compiler shows line numbers. Missing `;` or `}` are common. Fix first error first." },
        { title: "Comments", content: "`//` for single line, `/* ... */` for multi-line. Same as C." },
      ],
      1: [
        { title: "Printing (Level 1)", content: "`System.out.println(\"Hunter Exam: Applicant Accepted\");`" },
      ],
      2: [
        { title: "Variables & Arithmetic", content: "`int a = 15, b = 27; System.out.println(\"Sum: \" + (a + b));`" },
      ],
      3: [
        { title: "Input", content: "`Scanner sc = new Scanner(System.in); int n = sc.nextInt(); System.out.println(\"Double: \" + n * 2);`" },
      ],
      4: [
        { title: "Conditionals", content: "`if (n % 2 == 0) { System.out.println(\"Even\"); } else { System.out.println(\"Odd\"); }`" },
        { title: "Elif Chains", content: "`if (score >= 90) ... else if (score >= 60) ... else ...`" },
      ],
      5: [
        { title: "For Loops", content: "`for (int i = 1; i <= n; i++) { total += i; }` \u2014 same as C." },
        { title: "While Loops", content: "`while (n != 0) { count++; n = sc.nextInt(); }`" },
        { title: "Nested Loops", content: "Inner `System.out.print(\"*\");` outer `System.out.println();`" },
        { title: "Continue", content: "`if (n % 3 != 0) continue;` \u2014 skips to next iteration." },
      ],
      6: [
        { title: "Methods", content: "`static int square(int x) { return x * x; }` \u2014 `static` for class-level. Call: `square(5)`." },
        { title: "Multiple Parameters", content: "`static int multiply(int a, int b) { return a * b; }`" },
        { title: "Methods with Loops", content: "Loop inside method, `return total;` at end." },
      ],
      7: [
        { title: "Arrays", content: "`int[] nums = new int[5];` then `nums[i] = sc.nextInt();` \u2014 fixed size, zero-indexed." },
        { title: "Array Length", content: "`nums.length` gives count (property, not method). Use `for (int x : nums)` for values." },
        { title: "Finding Max", content: "Method takes `int[] nums`. Start with `nums[0]`, loop `for (int x : nums)`." },
      ],
      8: [
        { title: "String Length", content: "`name.length()` \u2014 method (with parentheses). `\"Gon\".length()` \u2192 3." },
        { title: "String Equality", content: "Use `.equals()`: `s1.equals(s2)`. `==` compares references (memory addresses)!" },
        { title: "Character Counting", content: "Loop `for (char c : word.toCharArray()) if (c == target) total++;`" },
      ],
      9: [
        { title: "Max String by Length", content: "`String[] names = new String[3];`. Compare `names[i].length()`." },
        { title: "Password Validation", content: "`pw.length() >= 8 && hasDigit` where `hasDigit` checks `Character.isDigit(c)` or `'0' <= c <= '9'`." },
        { title: "Counting Evens", content: "Method takes `int[] nums`. Loop, `if (x % 2 == 0) count++;`" },
      ],
      10: [
        { title: "Capstone: Final Exam", content: "`String[] names = new String[3]; int[] scores = new int[3];` Loop print PASS/FAIL. Method counts scores >= 60." },
      ],
    },
  };

  // Get docs up to and including current level
  const allDocs: Array<{ title: string; content: string }> = [];
  for (let lvl = 0; lvl <= currentLevel; lvl++) {
    const levelDocs = docsByLevel[lang]?.[lvl];
    if (levelDocs) {
      allDocs.push(...levelDocs);
    }
  }

  // If no docs yet (before any progress), show getting started
  if (allDocs.length === 0) {
    allDocs.push(
      { title: "Getting Started", content: "Complete trials to unlock documentation for each concept. Start with Trial 100 in Level 0." },
      { title: "Basics", content: "Each trial teaches one concept with a lesson. Read the lesson, write code, click Run Trial." }
    );
  }

  const langColors: Record<Language['key'], string> = { python: '#3776ab', c: '#00599c', java: '#ed8b00' };
  const langNames: Record<Language['key'], string> = { python: 'Python', c: 'C', java: 'Java' };

  return (
    <LanguageDoc
      name={`${langNames[lang]} (Level ${currentLevel})`}
      color={langColors[lang]}
      docs={allDocs}
    />
  );
}

function LanguageDoc({ name, color, docs }: { name: string; color: string; docs: Array<{ title: string; content: string }> }) {
  return (
    <div style={{
      border: `1px solid ${color}40`,
      borderLeft: `4px solid ${color}`,
      borderRadius: '4px',
      padding: '16px',
      background: 'var(--panel)'
    }}>
      <h4 style={{ color, marginBottom: '12px', fontSize: '14px' }}>{name}</h4>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', fontSize: '12px', color: 'var(--muted)' }}>
        {docs.map((d, i) => (
          <div key={i} style={{ lineHeight: '1.5' }}>
            <span style={{ color: 'var(--text)', fontWeight: 'bold' }}>{d.title}:</span> {d.content}
          </div>
        ))}
      </div>
    </div>
  );
}