/** Shared TypeScript types for the HxH Coding Trials GUI */

export interface Trial {
  num: number;
  title: string;
  narrative: string;
  lesson: Record<string, string>;
  cases: Array<{ stdin: string; expected: string }>;
  trial_type: string;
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

export interface CheckSetupResult {
  python: boolean;
  c: boolean;
  java: boolean;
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

export interface Language {
  key: 'python' | 'c' | 'java';
  label: string;
  ext: string;
}

export const LANGUAGES: Language[] = [
  { key: 'python', label: 'Python', ext: '.py' },
  { key: 'c', label: 'C', ext: '.c' },
  { key: 'java', label: 'Java', ext: '.java' }
];

export type TabId = 'trials' | 'notes' | 'about' | 'projects';

// Auth types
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

export interface AchievementsData {
  achievements: Array<{ id: string; name: string; desc: string; earned_at: string }>;
  xp: number;
  rank: string;
  current_streak: number;
  longest_streak: number;
}

// Project types
export interface Project {
  project_id: string;
  title: string;
  description: string;
  required_level: number;
  max_attempts: number;
  status?: string;
  locked?: boolean;
  lock_reason?: string;
  attempts_used?: number;
  working_dir?: string;
}

export interface SubmissionResult {
  attempt: number;
  passed: boolean;
  score: number;
  test_results: Record<string, { passed: number; total: number; weight: number }>;
  hints_revealed: string[];
  feedback: { overall: string; hints: string[]; next_steps: string[] };
  submitted_at: string;
  time_spent_seconds: number;
}