/** Code editor with syntax highlighting placeholder */

import { useEffect, useRef, useState, useCallback } from 'react';
import { store } from '../utils/state';
import { callApi } from '../utils/api';
import { DESIGN_TOKENS } from '../animation/tokens';

export function CodeEditor(): JSX.Element {
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const [code, setCode] = useState(store.getState().editorCode);
  const [lesson, setLesson] = useState(store.getState().editorLesson);
  const [locked, setLocked] = useState(store.getState().trialLocked);
  const [selectedTrial, setSelectedTrial] = useState(store.getState().selectedTrial);
  const [selectedLang, setSelectedLang] = useState(store.getState().selectedLang);
  const [validationHint, setValidationHint] = useState<string>('');
  const [showHint, setShowHint] = useState(false);

  useEffect(() => {
    const unsubscribe = store.subscribe(state => {
      setCode(state.editorCode);
      setLesson(state.editorLesson);
      setLocked(state.trialLocked);
      setSelectedTrial(state.selectedTrial);
      setSelectedLang(state.selectedLang);
    });
    return unsubscribe;
  }, []);

  // Fetch validation hint when trial or language changes
  const fetchValidationHint = useCallback(async () => {
    if (!selectedTrial) return;
    const response = await callApi(
      () => window.pywebview.api.get_validation_hint(selectedLang, selectedTrial),
      { ok: false, hint: '' }
    );
    if (response.ok && response.hint) {
      setValidationHint(response.hint);
    }
  }, [selectedTrial, selectedLang]);

  useEffect(() => {
    fetchValidationHint();
  }, [fetchValidationHint]);

  // Sync editor content to store
  const handleChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    const newCode = e.target.value;
    setCode(newCode);
    store.setEditorCode(newCode);
  };

  // Handle Tab key for indentation
  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Tab') {
      e.preventDefault();
      const textarea = textareaRef.current;
      if (textarea) {
        const start = textarea.selectionStart;
        const end = textarea.selectionEnd;
        const newCode = code.substring(0, start) + '    ' + code.substring(end);
        setCode(newCode);
        store.setEditorCode(newCode);
        // Move cursor after the inserted spaces
        setTimeout(() => {
          if (textarea) {
            textarea.selectionStart = textarea.selectionEnd = start + 4;
          }
        }, 0);
      }
    }
  };

  if (!selectedTrial) {
    return (
      <div id="editor-placeholder">
        <p style={{ color: 'var(--muted)', textAlign: 'center', marginTop: '60px' }}>
          Select a trial from the sidebar to begin
        </p>
      </div>
    );
  }

  const trial = store.getState().trials.find(t => t.num === selectedTrial);
  const trialType = trial?.trial_type?.toUpperCase() || 'UNKNOWN';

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
  const typeColor = typeColors[trialType] || DESIGN_TOKENS.colors.muted;

  return (
    <div>
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '16px' }}>
        <h2 id="trial-title">{trial ? `Trial ${String(selectedTrial).padStart(2, '0')}: ${trial.title}` : 'Select a trial'}</h2>
        <span className="trial-type-badge" style={{
          background: typeColor + '20',
          borderColor: typeColor,
          color: typeColor
        } as React.CSSProperties}>
          {trialType}
        </span>
      </header>

      {lesson && (
        <div id="lesson-box">
          <div id="lesson-header">
            <span id="lesson-label">LESSON</span>
            <button id="lesson-toggle" onClick={() => {
              const box = document.getElementById('lesson-box');
              box?.classList.toggle('collapsed');
            }}>
              Hide Lesson
            </button>
          </div>
          <pre id="lesson-text">{lesson}</pre>
        </div>
      )}

      {validationHint && !showHint && (
        <div id="validation-hint" style={{
          background: 'var(--panel)',
          border: `1px solid ${typeColor}40`,
          borderLeft: `4px solid ${typeColor}`,
          borderRadius: '4px',
          padding: '12px 16px',
          marginBottom: '16px',
          fontSize: '13px',
          color: 'var(--text)',
          display: 'flex',
          alignItems: 'center',
          gap: '12px'
        }}>
          <span style={{ color: typeColor, fontWeight: 'bold' }}>💡 HINT:</span>
          <span>{validationHint}</span>
          <button
            onClick={() => setShowHint(true)}
            style={{
              marginLeft: 'auto',
              background: 'none',
              border: 'none',
              color: 'var(--muted)',
              cursor: 'pointer',
              fontSize: '12px'
            }}
          >
            Show Lesson Reference
          </button>
        </div>
      )}

      {showHint && lesson && (
        <div id="lesson-reference" style={{
          background: 'var(--bg)',
          border: `1px solid ${typeColor}20`,
          borderRadius: '4px',
          padding: '12px 16px',
          marginBottom: '16px',
          fontSize: '13px',
          color: 'var(--muted)',
          fontFamily: 'var(--font-mono)',
          whiteSpace: 'pre-wrap'
        }}>
          {lesson}
          <button
            onClick={() => setShowHint(false)}
            style={{
              marginTop: '12px',
              background: 'none',
              border: 'none',
              color: typeColor,
              cursor: 'pointer',
              fontSize: '12px',
              fontWeight: 'bold'
            }}
          >
            Hide Lesson Reference
          </button>
        </div>
      )}

      <textarea
        ref={textareaRef}
        id="code-editor"
        value={code}
        onChange={handleChange}
        onKeyDown={handleKeyDown}
        disabled={locked}
        spellCheck={false}
        placeholder={locked ? 'This trial is locked. Complete the previous trial first.' : 'Write your solution here...'}
      />

      <div id="controls">
        <button
          id="run-btn"
          onClick={handleRun}
          disabled={locked || store.getState().loading}
        >
          {store.getState().loading ? 'RUNNING...' : 'RUN TRIAL'}
        </button>
        <span id="status">{store.getState().error || ''}</span>
      </div>

      <ResultsPanel />
    </div>
  );
}

async function handleRun() {
  const state = store.getState();
  const trialNum = state.selectedTrial;
  const token = state.authToken;
  if (!trialNum || state.loading) return;

  store.setState({ loading: true, error: null });

  const { callApi, unwrapDbResponse } = await import('../utils/api');

  let result: any;
  if (token) {
    // Use DB-aware method for authenticated users (returns double-wrapped response)
    const dbResponse = await callApi(
      () => window.pywebview.api.run_trial_structured_db(token, state.selectedLang, trialNum, state.editorCode),
      { ok: false, error: 'API unavailable' }
    );
    // Unwrap double-wrapped response: {ok: true, data: {ok: true, ...}}
    result = unwrapDbResponse(dbResponse as any) ?? dbResponse;
  } else {
    // Use legacy file-based method (single-wrapped)
    result = await callApi(
      () => window.pywebview.api.save_and_run(state.selectedLang, trialNum, state.editorCode),
      { ok: false, error: 'API unavailable' }
    );
  }

  store.setState({
    loading: false,
    lastResult: result,
    error: result?.error || null
  });

  // Refresh progress if trial was newly passed
  if (result?.newly_passed) {
    await refreshProgress(token || undefined);
  }
}

async function refreshProgress(token?: string) {
  const { callApi, unwrapDbResponse } = await import('../utils/api');

  // Refresh trial progress
  let progress;
  if (token) {
    const res = await callApi(
      () => window.pywebview.api.get_progress_db(token),
      { ok: false, error: 'API unavailable' }
    );
    progress = unwrapDbResponse(res)?.progress ?? null;
  } else {
    progress = await callApi(
      () => window.pywebview.api.get_progress(),
      null
    );
  }
  if (progress) {
    store.setState({ progress });
  }

  // Also refresh user profile (XP, rank, streak) if authenticated
  if (token) {
    const userRes = await callApi(
      () => window.pywebview.api.get_user_profile(token),
      { ok: false }
    );
    if (userRes.ok && userRes.user) {
      store.setUser(userRes.user);
    }
  }
}

function ResultsPanel(): JSX.Element {
  const [result, setResult] = useState<import('../types').RunResult | null>(store.getState().lastResult);

  useEffect(() => {
    const unsubscribe = store.subscribe(state => {
      setResult(state.lastResult);
    });
    return unsubscribe;
  }, []);

  if (!result) return <div id="results" />;

  if (result.locked) {
    return (
      <div id="results">
        <div className="result-error">{result.error}</div>
      </div>
    );
  }

  if (result.passed) {
    return (
      <div id="results">
        <div className="result-pass">
          ✓ Trial passed!{result.newly_passed && ` +${result.xp_awarded} XP`}
          {result.leveled_up && ' 🎉 LEVEL UP!'}
        </div>
      </div>
    );
  }

  return (
    <div id="results">
      <div className="result-fail">
        ✗ Output mismatch
        {result.hint && <div style={{ marginTop: '8px', color: 'var(--muted)' }}>{result.hint}</div>}
        <details style={{ marginTop: '8px' }}>
          <summary style={{ cursor: 'pointer', color: 'var(--muted)' }}>Show expected vs actual</summary>
          <pre style={{ marginTop: '8px', color: '#6fae7a' }}>Expected: {result.expected}</pre>
          <pre style={{ marginTop: '4px', color: '#c96a5a' }}>Actual: {result.stdout}</pre>
        </details>
      </div>
    </div>
  );
}