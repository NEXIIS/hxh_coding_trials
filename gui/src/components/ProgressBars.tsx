/** Progress bars for each language with XP/Rank/Streak - collapsible */

import { useEffect, useState } from 'react';
import { store } from '../utils/state';
import type { UserProfile } from '../types';

export function ProgressBars(): JSX.Element {
  const [progress, setProgress] = useState(store.getState().progress);
  const [user, setUser] = useState<UserProfile | null>(store.getState().user);
  const [isAuthenticated, setIsAuthenticated] = useState(store.getState().isAuthenticated);
  const [expanded, setExpanded] = useState(true); // Start expanded

  useEffect(() => {
    const unsubscribe = store.subscribe(state => {
      setProgress(state.progress);
      setUser(state.user);
      setIsAuthenticated(state.isAuthenticated);
    });
    return unsubscribe;
  }, []);

  if (!progress) return <div id="progress-bars" />;

  return (
    <div id="progress-bars">
      <button
        className="progress-toggle"
        onClick={() => setExpanded(!expanded)}
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          width: '100%',
          padding: '8px 4px',
          background: 'transparent',
          border: '1px solid var(--border)',
          borderRadius: '4px',
          color: 'var(--muted)',
          fontFamily: 'var(--font-mono)',
          fontSize: '11px',
          textTransform: 'uppercase',
          letterSpacing: '0.5px',
          cursor: 'pointer',
          marginBottom: '8px'
        }}
      >
        <span>LANGUAGE PROGRESS</span>
        <span style={{ transition: 'transform 0.2s ease', transform: expanded ? 'rotate(180deg)' : 'rotate(0deg)' }}>
          ▼
        </span>
      </button>

      {expanded && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          {(['python', 'c', 'java'] as const).map(lang => {
            const p = progress[lang];
            const percent = p.total > 0 ? (p.passed_count / p.total) * 100 : 0;
            return (
              <div key={lang} className="progress-row">
                <div className="progress-label">
                  <span>{lang.toUpperCase()}</span>
                  <span>{p.passed_count} / {p.total}</span>
                </div>
                <div className="progress-track">
                  <div
                    className="progress-fill"
                    style={{ width: `${percent}%` }}
                  />
                </div>
              </div>
            );
          })}

          {isAuthenticated && user && (
            <div style={{ marginTop: '16px', paddingTop: '16px', borderTop: '1px solid var(--border)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px', fontSize: '12px' }}>
                <span style={{ color: 'var(--gold)', fontWeight: 'bold' }}>{user.rank}</span>
                <span style={{ color: 'var(--muted)' }}>XP: {user.xp}</span>
              </div>
              <div style={{
                height: '6px',
                background: 'var(--border)',
                borderRadius: '3px',
                overflow: 'hidden'
              }}>
                <div
                  style={{
                    width: `${Math.min((user.xp % 1000) / 10, 100)}%`,
                    height: '100%',
                    background: 'linear-gradient(90deg, var(--gold), #ffd700)',
                    borderRadius: '3px',
                    transition: 'width 0.3s ease'
                  }}
                />
              </div>
              <div style={{ fontSize: '11px', color: 'var(--muted)', marginTop: '4px' }}>
                Streak: {user.daily_streak} day(s) {user.daily_streak > 0 ? '🔥' : ''}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}