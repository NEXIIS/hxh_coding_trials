/** API bridge to pywebview-exposed Python backend */

declare global {
  interface Window {
    pywebview: {
      api: Api;
    };
  }
}

export interface Api {
  // Auth methods
  register(username: string, password: string): Promise<AuthResult>;
  login(username: string, password: string): Promise<AuthResult>;
  logout(): Promise<{ ok: boolean; message: string }>;
  validate_session(token: string): Promise<ValidateSessionResult>;
  get_current_user(token: string): Promise<ValidateSessionResult>;
  get_user_profile(token: string): Promise<{ ok: boolean; user?: UserProfile }>;

  // File-based methods (legacy, single-user)
  check_setup(): Promise<CheckSetupResult>;
  list_trials(): Promise<Trial[]>;
  get_progress(): Promise<ProgressSummary>;
  get_solution(lang: string, trial_num: number): Promise<SolutionResponse>;
  save_and_run(lang: string, trial_num: number, code: string): Promise<RunResult>;
  get_levels(): Promise<Level[]>;
  get_overview(): Promise<Overview>;
  list_notes(): Promise<Note[]>;
  add_note(text: string): Promise<{ ok: boolean; note?: Note }>;
  delete_note(note_id: number): Promise<{ ok: boolean }>;
  get_validation_hint(lang: string, trial_num: number): Promise<{ ok: boolean; hint: string }>;

  // Database-aware methods (multi-user, require token) - return wrapped {ok: boolean, data: {ok: boolean, ...}}
  get_progress_db(token: string): Promise<{ ok: boolean; data?: { ok: boolean; progress?: ProgressSummary; error?: string }; error?: string }>;
  get_overview_db(token: string): Promise<{ ok: boolean; data?: { ok: boolean; overview?: Overview; error?: string }; error?: string }>;
  get_achievements_db(token: string, lang: string): Promise<{ ok: boolean; data?: { ok: boolean; achievements: any[]; xp: number; rank: string; current_streak: number; longest_streak: number; error?: string }; error?: string }>;
  get_notes_db(token: string): Promise<{ ok: boolean; data?: { ok: boolean; notes: Note[]; error?: string }; error?: string }>;
  add_note_db(token: string, title: string, content: string): Promise<{ ok: boolean; note?: Note; error?: string }>;
  delete_note_db(token: string, note_id: number): Promise<{ ok: boolean; error?: string }>;
  run_trial_structured_db(token: string, lang: string, trial_num: number, code: string): Promise<RunResult>;
  get_solution_db(token: string, lang: string, trial_num: number): Promise<SolutionResponse>;
  list_projects_db(token: string): Promise<{ ok: boolean; projects: Record<string, any[]>; error?: string }>;
  start_project(token: string, lang: string, project_id: string): Promise<any>;
  get_project_files(token: string, lang: string, project_id: string): Promise<any>;
  save_project_files(token: string, lang: string, project_id: string, files: Record<string, string>): Promise<any>;
  submit_project(token: string, lang: string, project_id: string, files: Record<string, string>): Promise<any>;
  get_submission_history(token: string, lang: string, project_id: string): Promise<any>;
}

export interface AuthResult {
  ok: boolean;
  token?: string;
  user_id?: number;
  username?: string;
  message?: string;
  error?: string;
}

export interface ValidateSessionResult {
  ok: boolean;
  user_id?: number;
  username?: string;
  xp?: number;
  rank?: string;
  error?: string;
}

export interface UserProfile {
  id: number;
  username: string;
  xp: number;
  rank: string;
  daily_streak: number;
  created_at: string;
}

export interface CheckSetupResult {
  python: boolean;
  c: boolean;
  java: boolean;
}

export interface Trial {
  num: number;
  title: string;
  narrative: string;
  lesson: Record<string, string>;
  cases: Array<{ stdin: string; expected: string }>;
}

export interface Level {
  level: number;
  name: string;
  trials: number[];
}

export interface ProgressSummary {
  python: { passed_trials: number[]; passed_count: number; total: number };
  c: { passed_trials: number[]; passed_count: number; total: number };
  java: { passed_trials: number[]; passed_count: number; total: number };
}

export interface SolutionResponse {
  ok: boolean;
  code?: string;
  lesson?: string;
  locked?: boolean;
  error?: string;
}

export interface RunResult {
  ok: boolean;
  locked?: boolean;
  error?: string;
  passed?: boolean;
  stdout?: string;
  expected?: string;
  hint?: string;
  attempts?: number;
  total_attempts?: number;
  newly_passed?: boolean;
  xp_awarded?: number;
  leveled_up?: boolean;
}

export interface Note {
  id: number;
  title: string;
  content: string;
  created_at: string;
  updated_at: string;
}

export interface Overview {
  per_language: Record<string, {
    passed_count: number;
    total_trials: number;
    current_level: number;
    max_level: number;
  }>;
  levels: Array<{
    level: number;
    name: string;
    trials: number[];
    complete: Record<string, boolean>;
  }>;
}

/** DB API responses are double-wrapped: {ok, data: {ok, ...}} */
export interface DbResponse<T> {
  ok: boolean;
  data?: { ok: boolean } & T;
  error?: string;
}

/** Helper to call the pywebview API with error handling */
export async function callApi<T>(
  fn: () => Promise<T>,
  fallback: T
): Promise<T> {
  try {
    if (window.pywebview?.api) {
      return await fn();
    }
    console.warn('pywebview.api not available, using fallback');
    return fallback;
  } catch (e) {
    console.error('API call failed:', e);
    return fallback;
  }
}

/** Extract inner data from DB response (double-wrapped: {ok, data: {ok, ...}}) */
export function unwrapDbResponse<T>(response: DbResponse<T>): T | null {
  return response.ok && response.data?.ok ? response.data as T : null;
}