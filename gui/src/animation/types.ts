/** Animation system types - HxH themed */

export interface DesignTokens {
  colors: ColorTokens;
  easing: EasingTokens;
  durations: DurationTokens;
  particles: ParticleTokens;
  aura: AuraTokens;
}

export interface ColorTokens {
  // HxH palette
  nenGold: string;
  nenGoldDim: string;
  nenGreen: string;   // Ten
  nenRed: string;     // Ren
  nenBlue: string;    // Zetsu
  nenPurple: string;  // Hatsu
  bg: string;
  panel: string;
  border: string;
  text: string;
  muted: string;
}

export interface EasingTokens {
  // HxH-inspired curves
  nenFlow: string;        // Smooth, flowing like aura
  nenBurst: string;       // Explosive burst
  nenSettle: string;      // Gentle settle
  licenseReveal: string;  // Dramatic foil reveal
  cardFlip: string;       // Sharp card flip
  stagger: string;        // Staggered entrance
}

export interface DurationTokens {
  instant: number;
  fast: number;
  normal: number;
  slow: number;
  dramatic: number;
  licenseReveal: number;
  levelUp: number;
}

export interface ParticleTokens {
  aura: ParticleConfig;
  burst: ParticleConfig;
  trail: ParticleConfig;
  license: ParticleConfig;
}

export interface ParticleConfig {
  count: number;
  size: { min: number; max: number };
  life: { min: number; max: number };
  speed: { min: number; max: number };
  colors: string[];
  gravity: number;
  spread: number;
}

export interface AuraTokens {
  ten: AuraConfig;     // Calm, protective
  ren: AuraConfig;     // Aggressive, offensive
  zetsu: AuraConfig;   // Hidden, stealth
  hatsu: AuraConfig;   // Unique, personal
}

export interface AuraConfig {
  color: string;
  intensity: number;
  pulseSpeed: number;
  particleDensity: number;
}

// Animation primitives
export type EasingFunction = (t: number) => number;

export interface AnimationOptions {
  duration?: number;
  easing?: EasingFunction | keyof EasingTokens;
  delay?: number;
  staggerDelay?: number;
  fill?: 'forwards' | 'backwards' | 'both' | 'none';
  direction?: 'normal' | 'reverse' | 'alternate' | 'alternate-reverse';
  iterations?: number;
}

export interface Keyframe {
  offset?: number;
  easing?: EasingFunction;
  [property: string]: any;
}

export interface AnimationState {
  id: string;
  startTime: number;
  paused: boolean;
  completed: boolean;
  progress: number;
}

// RAF scheduler
export type Priority = 'high' | 'normal' | 'low';

export interface ScheduledAnimation {
  id: string;
  callback: (deltaTime: number, timestamp: number) => void;
  priority: Priority;
  startTime: number;
}

// Hooks
export interface UseAnimationReturn {
  play: (keyframes: Keyframe[], options?: AnimationOptions) => Promise<void>;
  pause: () => void;
  resume: () => void;
  cancel: () => void;
  progress: number;
  isPlaying: boolean;
}

export interface UseStaggerReturn {
  stagger: (items: any[], keyframes: Keyframe[], options?: AnimationOptions) => Promise<void>;
}

// HxH composed effects
export interface NenAuraOptions {
  type: 'ten' | 'ren' | 'zetsu' | 'hatsu';
  element?: HTMLElement;
  intensity?: number;
  duration?: number;
}

export interface LicenseRevealOptions {
  element: HTMLElement;
  onComplete?: () => void;
}

export interface TrialCardFlipOptions {
  element: HTMLElement;
  frontContent: React.ReactNode;
  backContent: React.ReactNode;
  onFlip?: () => void;
}

export interface RankUpSequenceOptions {
  element: HTMLElement;
  oldRank: string;
  newRank: string;
  onComplete?: () => void;
}

export interface ProgressBurstOptions {
  element: HTMLElement;
  amount: number;
  type: 'xp' | 'level' | 'achievement';
}