/** Entry point */

import React from 'react';
import { createRoot } from 'react-dom/client';
import { App } from './App';
import { initAnimationSystem } from './animation';
import './styles/main.css';

// Initialize HxH animation system (injects CSS variables)
initAnimationSystem();

const container = document.getElementById('root');
if (!container) {
  throw new Error('Root element not found');
}

createRoot(container).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);