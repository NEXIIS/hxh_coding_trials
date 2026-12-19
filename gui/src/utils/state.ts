/** Global reactive state management */

import type { Trial, Level, ProgressSummary, SolutionResponse, RunResult, CheckSetupResult, Note, Overview, Language, TabId, UserProfile, AuthResult } from '../types';

export interface AppState {
  // Setup
  setup: CheckSetupResult | null;

  // Trial data
  trials: Trial[];
  levels: Level[];

  // Progress
  progress: ProgressSummary | null;
  overview: Overview | null;

  // Current selection
  selectedLang: Language['key'];
  selectedTrial: number | null;
  currentTab: TabId;

  // Editor
  editorCode: string;
  editorLesson: string;
  trialLocked: boolean;

  // Results
  lastResult: RunResult | null;

  // Notes
  notes: Note[];

  // Onboarding (Level 0)
  onboardingStep: number;
  onboardingCompleted: boolean;
  onboardingNenType: string | null;

  // Auth state
  authToken: string | null;
  user: UserProfile | null;
  isAuthenticated: boolean;
  authError: string | null;
  showAuthModal: boolean;
  authMode: 'login' | 'register';

  // UI state
  loading: boolean;
  error: string | null;
}

export const initialState: AppState = {
  setup: null,
  trials: [],
  levels: [],
  progress: null,
  overview: null,
  selectedLang: 'python',
  selectedTrial: null,
  currentTab: 'trials',
  editorCode: '',
  editorLesson: '',
  trialLocked: false,
  lastResult: null,
  notes: [],
  onboardingStep: 0,
  onboardingCompleted: false,
  onboardingNenType: null,
  authToken: null,
  user: null,
  isAuthenticated: false,
  authError: null,
  showAuthModal: false,
  authMode: 'login',
  loading: false,
  error: null
};

// Simple reactive store with subscribers
type Listener = (state: AppState) => void;

class Store {
  private state: AppState = { ...initialState };
  private listeners: Set<Listener> = new Set();

  getState(): AppState {
    return this.state;
  }

  subscribe(listener: Listener): () => void {
    this.listeners.add(listener);
    return () => this.listeners.delete(listener);
  }

  setState(partial: Partial<AppState>): void {
    console.log('[Store] setState called with:', Object.keys(partial),
      partial.loading !== undefined ? 'loading=' + partial.loading : '',
      partial.trials !== undefined ? 'trials=' + partial.trials?.length : '',
      partial.levels !== undefined ? 'levels=' + partial.levels?.length : '',
      partial.progress !== undefined ? 'progress=' + !!partial.progress : '',
      partial.showAuthModal !== undefined ? 'showAuthModal=' + partial.showAuthModal : '',
      partial.authToken !== undefined ? 'authToken=' + (partial.authToken ? 'set' : 'null') : '',
      partial.isAuthenticated !== undefined ? 'isAuthenticated=' + partial.isAuthenticated : '');
    this.state = { ...this.state, ...partial };
    this.listeners.forEach(l => l(this.state));
  }

  // Convenience methods
  setSelectedLang(lang: Language['key']): void {
    this.setState({ selectedLang: lang });
  }

  setSelectedTrial(trial: number | null): void {
    this.setState({ selectedTrial: trial, lastResult: null, error: null });
  }

  setCurrentTab(tab: TabId): void {
    this.setState({ currentTab: tab });
  }

  setEditorCode(code: string): void {
    this.setState({ editorCode: code });
  }

  setLoading(loading: boolean): void {
    this.setState({ loading });
  }

  setError(error: string | null): void {
    this.setState({ error });
  }

  // Auth methods
  setAuthToken(token: string | null): void {
    this.setState({ authToken: token, isAuthenticated: !!token });
    if (token) {
      localStorage.setItem('hxh_auth_token', token);
    } else {
      localStorage.removeItem('hxh_auth_token');
    }
  }

  setUser(user: UserProfile | null): void {
    this.setState({ user });
  }

  setAuthError(error: string | null): void {
    this.setState({ authError: error });
  }

  setShowAuthModal(show: boolean): void {
    this.setState({ showAuthModal: show });
  }

  setAuthMode(mode: 'login' | 'register'): void {
    this.setState({ authMode: mode });
  }

  logout(): void {
    this.setState({
      authToken: null,
      user: null,
      isAuthenticated: false,
      showAuthModal: true,
      progress: null,
      overview: null,
      notes: [],
      selectedTrial: null,
      lastResult: null,
      editorCode: '',
      editorLesson: '',
      trialLocked: false
    });
    localStorage.removeItem('hxh_auth_token');
  }

  // Initialize auth from localStorage
  initAuth(): void {
    const token = localStorage.getItem('hxh_auth_token');
    if (token) {
      this.setState({ authToken: token, isAuthenticated: true });
    } else {
      this.setState({ showAuthModal: true });
    }
  }
}

export const store = new Store();

// Initialize auth on module load
store.initAuth();