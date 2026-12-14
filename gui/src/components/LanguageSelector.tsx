/** Language selector tabs */

import React, { useEffect, useState } from 'react';
import { store } from '../utils/state';
import { LANGUAGES, type Language } from '../types';

export function LanguageSelector(): JSX.Element {
  const [lang, setLang] = useState<Language['key']>(store.getState().selectedLang);

  useEffect(() => {
    const unsubscribe = store.subscribe(state => {
      setLang(state.selectedLang);
    });
    return unsubscribe;
  }, []);

  const handleSelect = (key: Language['key']) => {
    store.setSelectedLang(key);
    // Clear trial selection when language changes
    store.setSelectedTrial(null);
  };

  return (
    <div id="lang-selector">
      {LANGUAGES.map(l => (
        <button
          key={l.key}
          className={`lang-btn ${lang === l.key ? 'active' : ''}`}
          onClick={() => handleSelect(l.key)}
        >
          {l.label}
        </button>
      ))}
    </div>
  );
}