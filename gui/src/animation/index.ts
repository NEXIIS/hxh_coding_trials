/** HxH Animation System - Public API */

// Types
export * from './types';

// Design tokens
export {
  DESIGN_TOKENS,
  EASING_MAP,
  easingNenFlow,
  easingNenBurst,
  easingNenSettle,
  easingLicenseReveal,
  easingCardFlip,
  easingStagger,
  generateCSSVariables,
  prefersReducedMotion,
  onReducedMotionChange,
  lerp,
  clamp,
  random,
  randomChoice,
} from './tokens';

// Scheduler
export {
  getScheduler,
  scheduleAnimation,
  cancelAnimation,
  pauseAnimation,
  resumeAnimation,
  animateValue,
  staggerAnimations,
  sequenceAnimations,
} from './loop';

// Hooks
export {
  useReducedMotion,
  useAnimation,
  useStagger,
  useCountUp,
  useTypewriter,
  useParticles,
  useAura,
} from './hooks';

// Primitives
export {
  fade, fadeIn, fadeOut,
  slide, slideInFromLeft, slideInFromRight, slideInFromTop, slideInFromBottom,
  scale, popIn, popOut,
  countUp,
  typewriter,
  stagger,
  particleBurst,
  foilShimmer,
  rotate, flipCard,
} from './primitives';

// HxH Composed Effects
export {
  nenAura,
  stopNenAura,
  stopAllNenAuras,
  licenseReveal,
  trialCardFlip,
  rankUpSequence,
  progressBurst,
  onboardingStepTransition,
  onboardingNenTypeReveal,
} from './hxh';

// ============================================================================
// CONVENIENCE: Initialize animation system (injects CSS variables)
// ============================================================================

import { generateCSSVariables, DESIGN_TOKENS } from './tokens';

let initialized = false;

export function initAnimationSystem(): void {
  if (initialized || typeof document === 'undefined') return;

  // Inject CSS variables
  const style = document.createElement('style');
  style.textContent = generateCSSVariables(DESIGN_TOKENS);
  document.head.appendChild(style);

  initialized = true;
}

// Auto-initialize on import (client-side only)
if (typeof window !== 'undefined') {
  // Defer to after DOM ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initAnimationSystem);
  } else {
    initAnimationSystem();
  }
}