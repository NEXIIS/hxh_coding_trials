/** Progress bars for each language */

import { useEffect, useState } from 'react';
import { store } from '../utils/state';

export function ProgressBars(): JSX.Element {
  const [progress, setProgress] = useState(store.getState().progress);

  useEffect(() => {
    const unsubscribe = store.subscribe(state => {
      setProgress(state.progress);
    });
    return unsubscribe;
  }, []);

  if (!progress) return <div id="progress-bars" />;

  return (
    <div id="progress-bars">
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
    </div>
  );
}