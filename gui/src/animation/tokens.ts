/** HxH Design Tokens - Hunter x Hunter themed animation values */

import type { DesignTokens } from './types';

export type EasingFunction = (t: number) => number;

// ============================================================================
// EASING FUNCTIONS - HxH Inspired
// ============================================================================

/** Smooth aura flow - like Ten enveloping the body */
export const easingNenFlow: EasingFunction = (t) => {
  return t < 0.5
    ? 2 * t * t
    : 1 - Math.pow(-2 * t + 2, 2) / 2;
};

/** Explosive burst - like Ren unleashing */
export const easingNenBurst: EasingFunction = (t) => {
  const c4 = (2 * Math.PI) / 3;
  return Math.pow(2, -10 * t) * Math.sin((t * 10 - 0.75) * c4) + 1;
};

/** Gentle settle - aura stabilizing */
export const easingNenSettle: EasingFunction = (t) => {
  return 1 - Math.pow(1 - t, 3);
};

/** Dramatic foil reveal - Hunter License ceremony */
export const easingLicenseReveal: EasingFunction = (t) => {
  return t < 0.5
    ? Math.pow(2 * t, 3) / 2
    : 1 - Math.pow(-2 * t + 2, 3) / 2;
};

/** Sharp card flip */
export const easingCardFlip: EasingFunction = (t) => {
  return t < 0.5
    ? 8 * t * t * t * t
    : 1 - Math.pow(-2 * t + 2, 4) / 2;
};

/** Staggered entrance */
export const easingStagger: EasingFunction = (t) => {
  return t * t * (3 - 2 * t);
};

// Easing map for string lookup
export const EASING_MAP: Record<string, EasingFunction> = {
  nenFlow: easingNenFlow,
  nenBurst: easingNenBurst,
  nenSettle: easingNenSettle,
  licenseReveal: easingLicenseReveal,
  cardFlip: easingCardFlip,
  stagger: easingStagger,
};

// ============================================================================
// DESIGN TOKENS
// ============================================================================

export const DESIGN_TOKENS: DesignTokens = {
  colors: {
    nenGold: '#d4a24e',
    nenGoldDim: '#8a6d38',
    nenGreen: '#6fae7a',   // Ten - calm, healing
    nenRed: '#c96a5a',     // Ren - aggressive, power
    nenBlue: '#5a9fc9',    // Zetsu - stealth, concealment
    nenPurple: '#a87ac9',  // Hatsu - unique expression
    bg: '#0b1220',
    panel: '#131b2e',
    border: '#26314a',
    text: '#e8e6df',
    muted: '#8b93a7',
  },

  easing: {
    nenFlow: 'nenFlow',
    nenBurst: 'nenBurst',
    nenSettle: 'nenSettle',
    licenseReveal: 'licenseReveal',
    cardFlip: 'cardFlip',
    stagger: 'stagger',
  },

  durations: {
    instant: 0,
    fast: 150,
    normal: 300,
    slow: 500,
    dramatic: 800,
    licenseReveal: 1200,
    levelUp: 2000,
  },

  particles: {
    aura: {
      count: 30,
      size: { min: 2, max: 6 },
      life: { min: 800, max: 2000 },
      speed: { min: 20, max: 80 },
      colors: ['#d4a24e', '#e8c57a', '#f0d8a8', '#fff8e8'],
      gravity: -10,
      spread: Math.PI / 3,
    },
    burst: {
      count: 50,
      size: { min: 3, max: 10 },
      life: { min: 400, max: 1200 },
      speed: { min: 100, max: 300 },
      colors: ['#d4a24e', '#c96a5a', '#6fae7a', '#fff0d0'],
      gravity: 20,
      spread: Math.PI * 2,
    },
    trail: {
      count: 15,
      size: { min: 1, max: 4 },
      life: { min: 200, max: 600 },
      speed: { min: 10, max: 40 },
      colors: ['#d4a24e', '#e8c57a'],
      gravity: 0,
      spread: Math.PI / 6,
    },
    license: {
      count: 40,
      size: { min: 2, max: 8 },
      life: { min: 1000, max: 3000 },
      speed: { min: 30, max: 100 },
      colors: ['#d4a24e', '#f0d8a8', '#fff8e8', '#fff'],
      gravity: -5,
      spread: Math.PI / 2,
    },
  },

  aura: {
    ten: {
      color: '#6fae7a',
      intensity: 0.6,
      pulseSpeed: 2.5,
      particleDensity: 0.3,
    },
    ren: {
      color: '#c96a5a',
      intensity: 1.0,
      pulseSpeed: 1.2,
      particleDensity: 0.8,
    },
    zetsu: {
      color: '#5a9fc9',
      intensity: 0.3,
      pulseSpeed: 4.0,
      particleDensity: 0.1,
    },
    hatsu: {
      color: '#a87ac9',
      intensity: 0.8,
      pulseSpeed: 1.8,
      particleDensity: 0.5,
    },
  },
};

// ============================================================================
// CSS VARIABLE GENERATOR
// ============================================================================

/** Generate CSS custom properties from design tokens */
export function generateCSSVariables(tokens: DesignTokens = DESIGN_TOKENS): string {
  const { colors, durations } = tokens;
  return `
:root {
  /* HxH Animation Colors */
  --anim-nen-gold: ${colors.nenGold};
  --anim-nen-gold-dim: ${colors.nenGoldDim};
  --anim-nen-green: ${colors.nenGreen};
  --anim-nen-red: ${colors.nenRed};
  --anim-nen-blue: ${colors.nenBlue};
  --anim-nen-purple: ${colors.nenPurple};

  /* Durations */
  --anim-fast: ${durations.fast}ms;
  --anim-normal: ${durations.normal}ms;
  --anim-slow: ${durations.slow}ms;
  --anim-dramatic: ${durations.dramatic}ms;
  --anim-license: ${durations.licenseReveal}ms;
  --anim-levelup: ${durations.levelUp}ms;
}`;
}

// ============================================================================
// REDUCED MOTION DETECTION
// ============================================================================

/** Check if user prefers reduced motion */
export function prefersReducedMotion(): boolean {
  if (typeof window === 'undefined') return false;
  return window.matchMedia('(prefers-reduced-motion: reduce)').matches;
}

/** Subscribe to reduced motion changes */
export function onReducedMotionChange(callback: (reduced: boolean) => void): () => void {
  if (typeof window === 'undefined') return () => {};

  const mediaQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
  const handler = (e: MediaQueryListEvent) => callback(e.matches);

  mediaQuery.addEventListener('change', handler);
  return () => mediaQuery.removeEventListener('change', handler);
}

// ============================================================================
// UTILITY FUNCTIONS
// ============================================================================

/** Lerp between two values */
export function lerp(a: number, b: number, t: number): number {
  return a + (b - a) * t;
}

/** Clamp value between min and max */
export function clamp(value: number, min: number, max: number): number {
  return Math.max(min, Math.min(max, value));
}

/** Random value in range */
export function random(min: number, max: number): number {
  return Math.random() * (max - min) + min;
}

/** Random item from array */
export function randomChoice<T>(arr: T[]): T {
  return arr[Math.floor(Math.random() * arr.length)];
}