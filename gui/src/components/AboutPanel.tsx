/** About panel with stats and roadmap */

import { useEffect, useState } from 'react';
import { store } from '../utils/state';
import { callApi } from '../utils/api';
import type { Overview, CheckSetupResult } from '../types';

export function AboutPanel(): JSX.Element | null {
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

  if (currentTab !== 'about') return null;

  return (
    <div id="about-tab">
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

      <div style={{ marginTop: '24px', paddingTop: '16px', borderTop: '1px solid var(--border)' }}>
        <h3 style={{ color: 'var(--gold)', marginBottom: '12px', fontWeight: 'normal' }}>
          Account: {authToken ? 'Connected (Database)' : 'Local Only (File-based)'}
        </h3>
        <p style={{ color: 'var(--muted)', fontSize: '13px', lineHeight: '1.5' }}>
          {authToken
            ? 'Your progress is saved to your personal database account. Log in on any device to continue where you left off.'
            : 'Using local file storage. Register an account to enable cloud sync and multi-device progress.'}
        </p>
      </div>
    </div>
  );
}