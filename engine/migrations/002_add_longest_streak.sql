-- Add longest_streak column to users table
ALTER TABLE users ADD COLUMN longest_streak INTEGER DEFAULT 0;