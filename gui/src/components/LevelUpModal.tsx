/** Level up celebration modal */

import { useEffect, useState } from 'react';
import { store } from '../utils/state';

export function LevelUpModal(): JSX.Element | null {
  const [show, setShow] = useState(false);
  const [level, setLevel] = useState(0);
  const [lastResult, setLastResult] = useState<import('../types').RunResult | null>(store.getState().lastResult);

  useEffect(() => {
    const unsubscribe = store.subscribe(state => {
      setLastResult(state.lastResult);
      if (state.lastResult?.leveled_up && !show) {
        // Extract level from overview or progress
        const langInfo = state.overview?.per_language?.[state.selectedLang];
        setLevel(langInfo?.current_level || 1);
        setShow(true);
      }
    });
    return unsubscribe;
  }, [show]);

  if (!show) return null;

  const handleClose = () => {
    setShow(false);
  };

  return (
    <div id="level-up-modal" onClick={handleClose}>
      <div id="level-up-card" onClick={e => e.stopPropagation()}>
        <div id="level-up-kicker">LEVEL UP!</div>
        <div id="level-up-title">You reached Level {level}</div>
        <button id="level-up-close" onClick={handleClose}>
          Continue
        </button>
      </div>
    </div>
  );
}