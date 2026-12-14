-- HxH Coding Trials - Initial Schema
-- Run on first database creation

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    xp INTEGER DEFAULT 0,
    rank TEXT DEFAULT 'Applicant',
    daily_streak INTEGER DEFAULT 0,
    last_active_date DATE
);

-- Trial progress per user per language
CREATE TABLE IF NOT EXISTS trial_progress (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    lang TEXT NOT NULL,
    trial_num INTEGER NOT NULL,
    passed BOOLEAN DEFAULT FALSE,
    attempts INTEGER DEFAULT 0,
    first_passed_at TIMESTAMP,
    last_attempt_at TIMESTAMP,
    UNIQUE(user_id, lang, trial_num)
);

-- Capstone project progress per user
CREATE TABLE IF NOT EXISTS project_progress (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    lang TEXT NOT NULL,
    project_id TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'locked',
    started_at TIMESTAMP,
    current_attempt INTEGER DEFAULT 0,
    max_attempts INTEGER DEFAULT 4,
    working_dir TEXT,
    total_time_seconds INTEGER DEFAULT 0,
    UNIQUE(user_id, lang, project_id)
);

-- Project submission attempts
CREATE TABLE IF NOT EXISTS submissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    project_id TEXT NOT NULL,
    lang TEXT NOT NULL,
    attempt_num INTEGER NOT NULL,
    score REAL,
    passed BOOLEAN,
    test_results TEXT,  -- JSON
    hints_revealed TEXT,  -- JSON
    feedback TEXT,  -- JSON
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    time_spent_seconds INTEGER,
    UNIQUE(user_id, project_id, lang, attempt_num)
);

-- Notes per user
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Achievements per user
CREATE TABLE IF NOT EXISTS achievements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    achievement_id TEXT NOT NULL,
    earned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, achievement_id)
);

-- Session tokens (for CLI)
CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash TEXT UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NOT NULL
);

-- Indexes for common queries
CREATE INDEX IF NOT EXISTS idx_trial_progress_user_lang ON trial_progress(user_id, lang);
CREATE INDEX IF NOT EXISTS idx_project_progress_user_lang ON project_progress(user_id, lang);
CREATE INDEX IF NOT EXISTS idx_submissions_user_project ON submissions(user_id, project_id, lang);
CREATE INDEX IF NOT EXISTS idx_notes_user ON notes(user_id);
CREATE INDEX IF NOT EXISTS idx_sessions_token ON sessions(token_hash);
CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);