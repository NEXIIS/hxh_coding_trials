/** Trial list grouped by level with lock states */

import { useEffect, useState } from 'react';
import { store } from '../utils/state';
import { callApi, unwrapDbResponse } from '../utils/api';
import { DESIGN_TOKENS } from '../animation/tokens';
import type { Trial, Level, ProgressSummary } from '../types';

export function TrialList(): JSX.Element {
  const [trials, setTrials] = useState<Trial[]>(store.getState().trials);
  const [levels, setLevels] = useState<Level[]>(store.getState().levels);
  const [progress, setProgress] = useState<ProgressSummary | null>(store.getState().progress);
  const [selectedLang, setSelectedLang] = useState(store.getState().selectedLang);
  const [selectedTrial, setSelectedTrial] = useState(store.getState().selectedTrial);
  const [authToken, setAuthToken] = useState(store.getState().authToken);

  useEffect(() => {
    const unsubscribe = store.subscribe(state => {
      console.log('[TrialList] Store update:', {
        trials: state.trials?.length,
        levels: state.levels?.length,
        progress: !!state.progress
      });
      setTrials(state.trials);
      setLevels(state.levels);
      setProgress(state.progress);
      setSelectedLang(state.selectedLang);
      setSelectedTrial(state.selectedTrial);
      setAuthToken(state.authToken);
    });
    return unsubscribe;
  }, []);

  console.log('[TrialList] Render:', { trials: trials.length, levels: levels.length, progress: !!progress });

  if (!trials.length || !levels.length || !progress) {
    console.log('[TrialList] Early return - missing data');
    return <ul id="trial-list" />;
  }

  // Ensure progress has all language keys
  const safeProgress = {
    python: progress.python || { passed_trials: [], passed_count: 0, total: 0 },
    c: progress.c || { passed_trials: [], passed_count: 0, total: 0 },
    java: progress.java || { passed_trials: [], passed_count: 0, total: 0 },
  };

  const trialMap = new Map(trials.map(t => [t.num, t]));
  const passedTrials = safeProgress[selectedLang]?.passed_trials || [];

  // Get unlocked trial for this language (highest passed + 1, or first)
  const sequence = levels.flatMap(l => l.trials);
  let unlockedTrial: number | null = sequence[0] || null;
  for (const t of sequence) {
    if (!passedTrials.includes(t)) {
      unlockedTrial = t;
      break;
    }
  }

  // If no unlocked trial (all passed), show first trial
  if (unlockedTrial === null && sequence.length > 0) {
    unlockedTrial = sequence[0];
  }

  // Map trial type to color
  const typeColors: Record<string, string> = {
    OUTPUT: DESIGN_TOKENS.colors.nenGold,
    VARIABLES: DESIGN_TOKENS.colors.nenGreen,
    INPUT: DESIGN_TOKENS.colors.nenBlue,
    CONDITIONALS: DESIGN_TOKENS.colors.nenRed,
    LOOPS: DESIGN_TOKENS.colors.nenPurple,
    FUNCTIONS: DESIGN_TOKENS.colors.nenGold,
    ARRAYS: DESIGN_TOKENS.colors.nenGreen,
    STRINGS: DESIGN_TOKENS.colors.nenBlue,
    CAPSTONE: DESIGN_TOKENS.colors.nenPurple,
  };

  return (
    <ul id="trial-list">
      {levels.map(level => {
        const levelTrials = level.trials.map(num => trialMap.get(num)).filter(Boolean) as Trial[];
        if (!levelTrials.length) return null;

        // Check if level is current (has unlocked trial) or locked (all locked)
        const levelHasUnlocked = levelTrials.some(t => t.num === unlockedTrial);
        const levelAllLocked = levelTrials.every(t => t.num !== unlockedTrial && !passedTrials.includes(t.num));
        const levelComplete = levelTrials.every(t => passedTrials.includes(t.num));

        return (
          <li key={level.level} className={`level-group ${levelHasUnlocked ? 'current-level' : ''} ${levelAllLocked ? 'locked-group' : ''}`}>
            <div className="level-group-header">
              <span>Level {level.level}: {level.name}</span>
              {levelHasUnlocked && <span className="current-level-tag">CURRENT</span>}
              {levelComplete && <span className="current-level-tag" style={{borderColor: '#6fae7a', color: '#6fae7a'}}><span>✓</span> COMPLETE</span>}
            </div>
            {levelTrials.map(trial => {
              const isPassed = passedTrials.includes(trial.num);
              const isSelected = selectedTrial === trial.num;
              const isLocked = trial.num !== unlockedTrial && !isPassed;
              const trialType = trial.trial_type?.toUpperCase() || 'UNKNOWN';
              const typeColor = typeColors[trialType] || DESIGN_TOKENS.colors.muted;

              return (
                <button
                  key={trial.num}
                  className={`trial-item ${isSelected ? 'selected' : ''} ${isLocked ? 'locked' : ''}`}
                  onClick={() => !isLocked && handleSelectTrial(trial.num)}
                  disabled={isLocked}
                >
                  <span className="trial-info">
                    <span className="trial-type-badge" style={{
                      background: typeColor + '20',
                      borderColor: typeColor,
                      color: typeColor
                    } as React.CSSProperties}>
                      {trialType.slice(0, 3)}
                    </span>
                    <span>Trial {String(trial.num).padStart(2, '0')}: {trial.title}</span>
                  </span>
                  {isPassed && <span className="trial-check">✓</span>}
                  {isLocked && <span className="trial-lock-icon">🔒</span>}
                </button>
              );
            })}
          </li>
        );
      })}
    </ul>
  );
}

function handleSelectTrial(trialNum: number) {
  store.setSelectedTrial(trialNum);
  // Load the solution for this trial
  loadTrialSolution(trialNum);
}

async function loadTrialSolution(trialNum: number) {
  const state = store.getState();
  const token = state.authToken;

  if (token) {
    // Use DB-aware method for authenticated users
    const response = await callApi(
      () => window.pywebview.api.get_solution_db(token, state.selectedLang, trialNum),
      { ok: false, error: 'API unavailable', lesson: '', locked: true }
    );
    // Unwrap double-wrapped DB response: {ok: true, data: {ok: true, code, lesson, locked}}
    const data = unwrapDbResponse<{ ok: boolean; code?: string; lesson?: string; locked?: boolean; error?: string }>(response);
    if (data?.ok) {
      store.setState({
        editorCode: data.code || '',
        editorLesson: data.lesson || '',
        trialLocked: data.locked || false
      });
    } else {
      store.setState({
        editorCode: '',
        editorLesson: data?.lesson || '',
        trialLocked: true,
        error: data?.error || response.error || 'Failed to load trial'
      });
    }
  } else {
    // Use legacy file-based method
    const response = await callApi(
      () => window.pywebview.api.get_solution(state.selectedLang, trialNum),
      { ok: false, error: 'API unavailable', lesson: '', locked: true }
    );
    if (response.ok) {
      store.setState({
        editorCode: response.code || '',
        editorLesson: response.lesson || '',
        trialLocked: response.locked || false
      });
    } else {
      store.setState({
        editorCode: '',
        editorLesson: response.lesson || '',
        trialLocked: true,
        error: response.error || 'Failed to load trial'
      });
    }
  }
}