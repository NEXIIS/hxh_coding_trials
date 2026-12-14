/** Tab bar for Trials/Notes/About */

import { useEffect, useState } from 'react';
import { store } from '../utils/state';
import type { TabId } from '../types';

export function TabBar(): JSX.Element {
  const [currentTab, setCurrentTab] = useState<TabId>(store.getState().currentTab);

  useEffect(() => {
    const unsubscribe = store.subscribe(state => {
      setCurrentTab(state.currentTab);
    });
    return unsubscribe;
  }, []);

  const tabs: Array<{ id: TabId; label: string }> = [
    { id: 'trials', label: 'TRIALS' },
    { id: 'notes', label: 'NOTES' },
    { id: 'about', label: 'ABOUT' }
  ];

  return (
    <div id="tab-bar">
      {tabs.map(tab => (
        <button
          key={tab.id}
          className={`tab-btn ${currentTab === tab.id ? 'active' : ''}`}
          onClick={() => store.setCurrentTab(tab.id)}
        >
          {tab.label}
        </button>
      ))}
    </div>
  );
}