/** About panel with stats, roadmap, and documentation */

import { useEffect, useState } from 'react';
import { store } from '../utils/state';
import { callApi } from '../utils/api';
import type { Overview, CheckSetupResult } from '../types';

export function AboutPanel(): JSX.Element {
  const [overview, setOverview] = useState<Overview | null>(store.getState().overview);
  const [setup, setSetup] = useState<CheckSetupResult | null>(store.getState().setup);
  const [currentTab, setCurrentTab] = useState(store.getState().currentTab);
  const [authToken, setAuthToken] = useState(store.getState().authToken);

  useEffect(() => {
    const unsubscribe = store.subscribe(state => {
      setOverview(state.overview);
      setSetup(state.setup);
      setCurrentTab(state.currentTab);
      setAuthToken(state.authToken);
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
                    l.complete[lang] ? ' ✓' : ' ✗'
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
              Showing docs for <strong>{currentLang}</strong> (Level {overview.per_language[currentLang]?.current_level || 0}).
              <br />
              Progress: {overview.per_language[currentLang]?.passed_count || 0}/{overview.per_language[currentLang]?.total_trials || 0} trials passed.
            </>
          ) : (
            'Log in to see personalized documentation based on your progress.'
          )}
        </p>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <LanguageDoc
            name="Python"
            color="#3776ab"
            docs={[
              { title: "Getting Started", content: "Python is an interpreted, high-level language. Trials use print() for output, input() for input, and standard control flow (if/else, for/while loops, functions)." },
              { title: "Variables", content: "No type declarations needed: `x = 42`, `name = \"Gon\"`, `is_hunter = True`" },
              { title: "Functions", content: "Define with `def name(params):` and return with `return value`. Call with `name(args)`." },
              { title: "Lists/Dicts", content: "Lists: `[1, 2, 3]`, Dicts: `{'key': 'value'}`. Use `.append()`, `.pop()`, `len()`." },
              { title: "String Methods", content: "`.strip()`, `.split()`, `.join()`, `.replace()`, f-strings: `f\"Hello {name}\"`" },
            ]}
          />
          <LanguageDoc
            name="C"
            color="#00599c"
            docs={[
              { title: "Getting Started", content: "C is a compiled language. Code goes in `main()` function. Include headers: `#include <stdio.h>`" },
              { title: "Variables", content: "Declare with types: `int x = 42;`, `char name[] = \"Gon\";`, `float pi = 3.14;`" },
              { title: "Input/Output", content: "Output: `printf(\"format\", args);`, Input: `scanf(\"format\", &var);`" },
              { title: "Control Flow", content: "if/else, for/while loops same as Python but with braces `{}` and semicolons `;`" },
              { title: "Functions", content: "Return type required: `int add(int a, int b) { return a + b; }`" },
            ]}
          />
          <LanguageDoc
            name="Java"
            color="#ed8b00"
            docs={[
              { title: "Getting Started", content: "Java is compiled to bytecode. All code in classes. Entry point: `public static void main(String[] args)`" },
              { title: "Variables", content: "Typed: `int x = 42;`, `String name = \"Gon\";`, `boolean flag = true;`" },
              { title: "Input/Output", content: "Output: `System.out.println(...);`, Input: `Scanner sc = new Scanner(System.in); sc.nextLine();`" },
              { title: "Control Flow", content: "Similar to C but with `String` methods, `ArrayList`, etc." },
              { title: "Classes/Methods", content: "Methods in classes: `public static int add(int a, int b) { return a + b; }`" },
            ]}
          />
        </div>
      </div>

      <div className="about-section">
        <h3 style={{ color: 'var(--gold)', marginBottom: '16px', fontWeight: 'normal' }}>About HxH Coding Trials</h3>
        <div style={{ color: 'var(--text)', lineHeight: '1.7', fontSize: '13px' }}>
          <p style={{ marginBottom: '12px' }}>
            <strong>Hunter Exam – Coding Trials</strong> is a gamified programming curriculum inspired by
            <em>Hunter × Hunter</em>. Progress through 10 levels (plus Level 0 onboarding) across
            three languages: Python, C, and Java.
          </p>
          <p style={{ marginBottom: '12px' }}>
            <strong>Core Concepts:</strong>
          </p>
          <ul style={{ marginBottom: '12px', paddingLeft: '20px', color: 'var(--muted)' }}>
            <li><strong>Trials:</strong> Small coding challenges with automated verification</li>
            <li><strong>Locking System:</strong> Trials unlock in sequence (not by number) — complete prerequisites first</li>
            <li><strong>XP & Ranks:</strong> Earn XP for passing trials. Ranks: Applicant → Rookie → Examinee → Apprentice → Hunter → Pro Hunter</li>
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
            No secrets or proprietary algorithms — just standard programming exercises with HxH theming.
          </p>
        </div>
      </div>
    </div>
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