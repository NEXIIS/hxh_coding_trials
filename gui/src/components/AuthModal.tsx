/** Authentication modal for login/register */

import { useState, useEffect, useRef } from 'react';
import { store } from '../utils/state';
import { callApi } from '../utils/api';
import type { AuthResult } from '../types';
import { DESIGN_TOKENS } from '../animation/tokens';

export function AuthModal(): JSX.Element | null {
  const state = store.getState();
  if (!state.showAuthModal) return null;

  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [error, setError] = useState<string | null>(state.authError);
  const [loading, setLoading] = useState(false);
  const [authMode, setAuthMode] = useState<'login' | 'register'>(state.authMode);
  const usernameRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    setAuthMode(state.authMode);
    setError(state.authError);
    // Focus username input when modal opens
    setTimeout(() => usernameRef.current?.focus(), 100);
  }, [state.showAuthModal, state.authMode, state.authError]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);

    if (authMode === 'register') {
      if (password !== confirmPassword) {
        setError('Passwords do not match');
        setLoading(false);
        return;
      }
      if (password.length < 6) {
        setError('Password must be at least 6 characters');
        setLoading(false);
        return;
      }
    }

    try {
      let result: AuthResult;
      if (authMode === 'login') {
        result = await callApi(
          () => window.pywebview.api.login(username, password),
          { ok: false, error: 'API unavailable' }
        );
      } else {
        result = await callApi(
          () => window.pywebview.api.register(username, password),
          { ok: false, error: 'API unavailable' }
        );
      }

      if (result.ok && result.token) {
        console.log('[AuthModal] Auth successful, token received');
        store.setAuthToken(result.token);
        store.setAuthError(null);
        store.setShowAuthModal(false);

        // Initialize app with new auth
        console.log('[AuthModal] Calling initializeApp...');
        const { initializeApp } = await import('../hooks/useInitialization');
        await initializeApp();
        console.log('[AuthModal] initializeApp completed');
      } else {
        setError(result.error || 'Authentication failed');
      }
    } catch (e) {
      console.error('Auth error:', e);
      setError('Network error. Is the backend running?');
    } finally {
      setLoading(false);
    }
  };

  const handleSwitchMode = () => {
    const newMode = authMode === 'login' ? 'register' : 'login';
    setAuthMode(newMode);
    store.setAuthMode(newMode);
    setError(null);
    setUsername('');
    setPassword('');
    setConfirmPassword('');
  };

  return (
    <div className="auth-modal-overlay" onClick={(e) => {
      if (e.target === e.currentTarget) {
        // Don't close on backdrop click - require explicit action
      }
    }}>
      <div className="auth-modal" role="dialog" aria-modal="true" aria-labelledby="auth-title">
        <div className="auth-modal-header">
          <h2 id="auth-title" style={{ color: DESIGN_TOKENS.colors.nenGold }}>
            {authMode === 'login' ? 'LOG IN' : 'REGISTER'}
          </h2>
          <p style={{ color: 'var(--muted)', marginTop: '4px', fontSize: '14px' }}>
            {authMode === 'login'
              ? 'Enter your Hunter credentials'
              : 'Create your Hunter Exam account'}
          </p>
        </div>

        {error && (
          <div className="auth-error" style={{
            background: `${DESIGN_TOKENS.colors.nenRed}20`,
            border: `1px solid ${DESIGN_TOKENS.colors.nenRed}`,
            borderRadius: '4px',
            padding: '12px',
            marginBottom: '16px',
            color: DESIGN_TOKENS.colors.nenRed,
            fontSize: '13px'
          }}>
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit}>
          <div className="auth-field">
            <label htmlFor="username" style={{ display: 'block', marginBottom: '6px', fontSize: '13px', color: 'var(--muted)' }}>
              USERNAME
            </label>
            <input
              ref={usernameRef}
              id="username"
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              disabled={loading}
              autoComplete="username"
              required
              style={{
                width: '100%',
                padding: '12px 16px',
                background: 'var(--panel)',
                border: '1px solid var(--border)',
                borderRadius: '4px',
                color: 'var(--text)',
                fontSize: '14px',
                fontFamily: 'var(--font-mono)',
                outline: 'none',
                boxSizing: 'border-box'
              }}
            />
          </div>

          <div className="auth-field" style={{ marginTop: '16px' }}>
            <label htmlFor="password" style={{ display: 'block', marginBottom: '6px', fontSize: '13px', color: 'var(--muted)' }}>
              PASSWORD
            </label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              disabled={loading}
              autoComplete={authMode === 'login' ? 'current-password' : 'new-password'}
              required
              minLength={6}
              style={{
                width: '100%',
                padding: '12px 16px',
                background: 'var(--panel)',
                border: '1px solid var(--border)',
                borderRadius: '4px',
                color: 'var(--text)',
                fontSize: '14px',
                fontFamily: 'var(--font-mono)',
                outline: 'none',
                boxSizing: 'border-box'
              }}
            />
          </div>

          {authMode === 'register' && (
            <div className="auth-field" style={{ marginTop: '16px' }}>
              <label htmlFor="confirmPassword" style={{ display: 'block', marginBottom: '6px', fontSize: '13px', color: 'var(--muted)' }}>
                CONFIRM PASSWORD
              </label>
              <input
                id="confirmPassword"
                type="password"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                disabled={loading}
                autoComplete="new-password"
                required
                minLength={6}
                style={{
                  width: '100%',
                  padding: '12px 16px',
                  background: 'var(--panel)',
                  border: '1px solid var(--border)',
                  borderRadius: '4px',
                  color: 'var(--text)',
                  fontSize: '14px',
                  fontFamily: 'var(--font-mono)',
                  outline: 'none',
                  boxSizing: 'border-box'
                }}
              />
            </div>
          )}

          <button
            type="submit"
            disabled={loading || !username || !password || (authMode === 'register' && !confirmPassword)}
            style={{
              width: '100%',
              marginTop: '24px',
              padding: '14px',
              background: loading ? 'var(--border)' : DESIGN_TOKENS.colors.nenGold,
              border: 'none',
              borderRadius: '4px',
              color: loading ? 'var(--muted)' : '#0b1220',
              fontSize: '14px',
              fontWeight: 'bold',
              fontFamily: 'var(--font-mono)',
              cursor: loading ? 'not-allowed' : 'pointer',
              textTransform: 'uppercase',
              letterSpacing: '1px',
              transition: 'background 0.2s'
            }}
          >
            {loading ? 'PROCESSING...' : authMode === 'login' ? 'LOG IN' : 'REGISTER'}
          </button>
        </form>

        <div style={{ marginTop: '20px', textAlign: 'center', color: 'var(--muted)', fontSize: '13px' }}>
          <span>Don't have an account? </span>
          <button
            onClick={handleSwitchMode}
            style={{
              background: 'none',
              border: 'none',
              color: DESIGN_TOKENS.colors.nenGold,
              cursor: 'pointer',
              fontFamily: 'var(--font-mono)',
              fontSize: '13px',
              textDecoration: 'underline',
              padding: 0
            }}
          >
            {authMode === 'login' ? 'Register' : 'Log in'}
          </button>
        </div>

        <div style={{ marginTop: '16px', paddingTop: '16px', borderTop: '1px solid var(--border)', fontSize: '12px', color: 'var(--muted)', textAlign: 'center' }}>
          <p>Your progress is saved per account.</p>
          <p style={{ marginTop: '4px' }}>Session tokens expire after 30 days.</p>
        </div>
      </div>
    </div>
  );
}