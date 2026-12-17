/** Main App component */

import { useEffect, useState } from 'react';
import { store } from './utils/state';
import type { TabId } from './types';
import { LanguageSelector } from './components/LanguageSelector';
import { ProgressBars } from './components/ProgressBars';
import { TrialList } from './components/TrialList';
import { CodeEditor } from './components/CodeEditor';
import { NotesPanel } from './components/NotesPanel';
import { AboutPanel } from './components/AboutPanel';
import { LevelUpModal } from './components/LevelUpModal';
import { TabBar } from './components/TabBar';
import { Level0Onboarding } from './components/Level0Onboarding';
import { AuthModal } from './components/AuthModal';
import { initializeApp } from './hooks/useInitialization';

export function App(): JSX.Element {
  const [initialized, setInitialized] = useState(false);
  const [currentTab, setCurrentTab] = useState<TabId>(store.getState().currentTab);
  const [showOnboarding, setShowOnboarding] = useState(false);
  const [isAuthenticated, setIsAuthenticated] = useState(store.getState().isAuthenticated);
  const [user, setUser] = useState(store.getState().user);

  useEffect(() => {
    const unsubscribe = store.subscribe(state => {
      setCurrentTab(state.currentTab);
      setIsAuthenticated(state.isAuthenticated);
      setUser(state.user);
      // Show onboarding if not completed and onboarding step > 0
      setShowOnboarding(!state.onboardingCompleted && state.onboardingStep > 0);
    });
    return unsubscribe;
  }, []);

  // Initialize app data on mount
  useEffect(() => {
    console.log('[App] useEffect for initializeApp running - MOUNT');
    document.title = 'Hunter Exam -- MOUNTING';
    let mounted = true;
    console.log('[App] Calling initializeApp...');
    initializeApp().then(() => {
      console.log('[App] initializeApp promise resolved');
      document.title = 'Hunter Exam -- INIT DONE';
      if (mounted) setInitialized(true);
    }).catch(e => {
      console.error('[App] initializeApp failed:', e);
      document.title = 'Hunter Exam -- INIT ERROR';
      if (mounted) setInitialized(true); // Still set initialized to show auth modal
    });
    return () => {
      console.log('[App] useEffect cleanup');
      mounted = false;
    };
  }, []);

  if (!initialized) {
    return (
      <div id="app">
        <div style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          height: '100vh',
          color: 'var(--muted)',
          fontFamily: 'var(--font-mono)'
        }}>
          Loading Hunter Exam...
        </div>
        <AuthModal />
      </div>
    );
  }

  return (
    <div id="app">
      <AuthModal />
      {showOnboarding && <Level0Onboarding />}
      <aside id="sidebar">
        <header id="sidebar-header">
          <h1>HUNTER EXAM</h1>
          {isAuthenticated && user && (
            <div id="user-profile" style={{
              marginTop: '12px',
              padding: '12px',
              background: 'var(--panel)',
              border: '1px solid var(--border)',
              borderRadius: '4px',
              fontSize: '12px'
            }}>
              <div style={{ color: 'var(--muted)', marginBottom: '4px' }}>CURRENT HUNTER</div>
              <div style={{ fontWeight: 'bold', color: 'var(--text)' }}>
                {user.username}
              </div>
              <div style={{ color: 'var(--muted)', marginTop: '4px' }}>
                Rank: {user.rank} | XP: {user.xp}
              </div>
              <div style={{ color: 'var(--muted)', fontSize: '11px', marginTop: '4px' }}>
                Streak: {user.daily_streak} day(s)
              </div>
              <button
                onClick={async () => {
                  store.logout();
                  // Re-initialize app after logout
                  const { initializeApp } = await import('./hooks/useInitialization');
                  initializeApp();
                }}
                style={{
                  marginTop: '12px',
                  width: '100%',
                  padding: '8px',
                  background: 'transparent',
                  border: '1px solid var(--border)',
                  borderRadius: '4px',
                  color: 'var(--muted)',
                  fontSize: '12px',
                  fontFamily: 'var(--font-mono)',
                  cursor: 'pointer',
                  textTransform: 'uppercase'
                }}
              >
                Log Out
              </button>
            </div>
          )}
        </header>
        <LanguageSelector />
        <ProgressBars />
        <TrialList />
      </aside>

      <main id="main-panel">
        <TabBar />
        <div className={`tab-panel ${currentTab === 'trials' ? 'active' : ''}`}>
          <CodeEditor />
        </div>
        <div className={`tab-panel ${currentTab === 'notes' ? 'active' : ''}`}>
          <NotesPanel />
        </div>
        <div className={`tab-panel ${currentTab === 'about' ? 'active' : ''}`}>
          <AboutPanel />
        </div>
        <LevelUpModal />
      </main>
    </div>
  );
}