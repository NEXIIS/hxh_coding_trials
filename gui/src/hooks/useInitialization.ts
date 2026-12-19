/** App initialization - loads all data from Python backend */

import { store } from '../utils/state';
import { callApi, unwrapDbResponse } from '../utils/api';
import type { Trial, Level, ProgressSummary, Overview, CheckSetupResult } from '../types';

export async function initializeApp(): Promise<void> {
  console.log('[initializeApp] START - called');
  store.setState({ loading: true, error: null });

  try {
    // Check if we have a stored auth token
    const token = store.getState().authToken;
    console.log('[initializeApp] authToken:', token ? 'present' : 'null');

    if (token) {
      // Validate session and load user profile
      const sessionResult = await callApi(
        () => window.pywebview.api.validate_session(token),
        { ok: false, error: 'API unavailable' }
      );

      if (sessionResult.ok) {
        // Session valid - load user profile and DB-aware data
        const userProfile = await callApi(
          () => window.pywebview.api.get_user_profile(token),
          { ok: false }
        );

        if (userProfile.ok && userProfile.user) {
          store.setUser(userProfile.user);

          // Load all DB-aware data in parallel
          const [setup, trials, levels, progressRes, overviewRes, notesRes, achievementsRes] = await Promise.all([
            callApi(() => window.pywebview.api.check_setup(), { python: false, c: false, java: false }),
            callApi(() => window.pywebview.api.list_trials(), []),
            callApi(() => window.pywebview.api.get_levels(), []),
            callApi(() => window.pywebview.api.get_progress_db(token), { ok: false, error: 'API unavailable' }),
            callApi(() => window.pywebview.api.get_overview_db(token), { ok: false, error: 'API unavailable' }),
            callApi(() => window.pywebview.api.get_notes_db(token), { ok: false, error: 'API unavailable' }),
            callApi(() => window.pywebview.api.get_achievements_db(token, store.getState().selectedLang), { ok: false, error: 'API unavailable' })
          ]);

          // DEBUG: Log all responses
          console.log('[initializeApp] DEBUG responses:', {
            setup,
            trialsCount: trials.length,
            levelsCount: levels.length,
            progressRes,
            overviewRes,
            notesRes,
            achievementsRes
          });

          // Unwrap DB-aware responses (they return {ok: true, data: {ok: true, ...}})
          const progress = unwrapDbResponse(progressRes)?.progress ?? { python: { passed_trials: [], passed_count: 0, total: 0 }, c: { passed_trials: [], passed_count: 0, total: 0 }, java: { passed_trials: [], passed_count: 0, total: 0 } };
          const overview = unwrapDbResponse(overviewRes)?.overview ?? { per_language: {}, levels: [] };
          const notes = unwrapDbResponse(notesRes)?.notes ?? [];

          store.setState({
            setup,
            trials: trials as Trial[],
            levels: levels as Level[],
            progress: progress as ProgressSummary,
            overview: overview as Overview,
            notes: notes,
            loading: false
          });

          // Auto-select first unlocked trial for default language
          const state = store.getState();
          if (state.selectedTrial === null && trials.length > 0) {
            const sequence = levels.flatMap(l => l.trials);
            const passedTrials = progress?.[state.selectedLang]?.passed_trials || [];
            let firstUnlocked = sequence[0];
            for (const t of sequence) {
              if (!passedTrials.includes(t)) {
                firstUnlocked = t;
                break;
              }
            }
            store.setSelectedTrial(firstUnlocked);
            await loadTrialSolution(firstUnlocked, token);
          }
          return;
        }
      }

      // Session invalid - clear token and show auth modal
      store.setAuthToken(null);
      store.setShowAuthModal(true);
      store.setState({ loading: false });
      return;
    }

    // No token - show auth modal
    store.setShowAuthModal(true);
    store.setState({ loading: false });

  } catch (e) {
    console.error('[initializeApp] FAILED:', e);
    store.setState({
      loading: false,
      error: 'Failed to initialize. Is the Python backend running?',
      showAuthModal: true
    });
  }
  console.log('[initializeApp] END - setting initialized would happen in App.tsx');
}

async function loadTrialSolution(trialNum: number, token?: string): Promise<void> {
  const state = store.getState();

  if (token) {
    // Use DB-aware method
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