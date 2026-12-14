/** Generic Animation Primitives - Building blocks for composed effects */

import { scheduleAnimation, cancelAnimation, animateValue } from './loop';
import { DESIGN_TOKENS, EASING_MAP, type EasingFunction, lerp, clamp } from './tokens';
import type { AnimationOptions, Keyframe } from './types';

// ============================================================================
// FADE
// ============================================================================

export interface FadeOptions extends AnimationOptions {
  from?: number;
  to?: number;
}

export function fade(
  element: HTMLElement,
  options: FadeOptions = {}
): Promise<void> {
  const { from = 0, to = 1, duration = DESIGN_TOKENS.durations.normal, easing = 'nenFlow' } = options;
  const easingFn = typeof easing === 'string' ? EASING_MAP[easing] ?? EASING_MAP.nenFlow : easing;

  return new Promise((resolve) => {
    const startTime = performance.now();
    element.style.opacity = String(from);

    const id = scheduleAnimation(
      (_, timestamp) => {
        const elapsed = timestamp - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const eased = easingFn(progress);
        const opacity = lerp(from, to, eased);
        element.style.opacity = String(opacity);
        return progress < 1;
      },
      { duration, onComplete: resolve }
    );
  });
}

export function fadeIn(element: HTMLElement, options?: FadeOptions): Promise<void> {
  return fade(element, { ...options, from: 0, to: 1 });
}

export function fadeOut(element: HTMLElement, options?: FadeOptions): Promise<void> {
  return fade(element, { ...options, from: 1, to: 0 });
}

// ============================================================================
// SLIDE
// ============================================================================

export interface SlideOptions extends AnimationOptions {
  from?: { x?: number; y?: number };
  to?: { x?: number; y?: number };
}

export function slide(
  element: HTMLElement,
  options: SlideOptions = {}
): Promise<void> {
  const {
    from = { x: 0, y: 0 },
    to = { x: 0, y: 0 },
    duration = DESIGN_TOKENS.durations.normal,
    easing = 'nenSettle'
  } = options;
  const easingFn = typeof easing === 'string' ? EASING_MAP[easing] ?? EASING_MAP.nenSettle : easing;

  return new Promise((resolve) => {
    const startTime = performance.now();

    const id = scheduleAnimation(
      (_, timestamp) => {
        const elapsed = timestamp - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const eased = easingFn(progress);

        const x = lerp(from.x ?? 0, to.x ?? 0, eased);
        const y = lerp(from.y ?? 0, to.y ?? 0, eased);

        element.style.transform = `translate(${x}px, ${y}px)`;
        return progress < 1;
      },
      { duration, onComplete: resolve }
    );
  });
}

export function slideInFromLeft(element: HTMLElement, distance = 50, options?: SlideOptions): Promise<void> {
  return slide(element, { ...options, from: { x: -distance, y: 0 }, to: { x: 0, y: 0 } });
}

export function slideInFromRight(element: HTMLElement, distance = 50, options?: SlideOptions): Promise<void> {
  return slide(element, { ...options, from: { x: distance, y: 0 }, to: { x: 0, y: 0 } });
}

export function slideInFromTop(element: HTMLElement, distance = 50, options?: SlideOptions): Promise<void> {
  return slide(element, { ...options, from: { x: 0, y: -distance }, to: { x: 0, y: 0 } });
}

export function slideInFromBottom(element: HTMLElement, distance = 50, options?: SlideOptions): Promise<void> {
  return slide(element, { ...options, from: { x: 0, y: distance }, to: { x: 0, y: 0 } });
}

// ============================================================================
// SCALE
// ============================================================================

export interface ScaleOptions extends AnimationOptions {
  from?: number;
  to?: number;
}

export function scale(
  element: HTMLElement,
  options: ScaleOptions = {}
): Promise<void> {
  const { from = 0, to = 1, duration = DESIGN_TOKENS.durations.fast, easing = 'nenBurst' } = options;
  const easingFn = typeof easing === 'string' ? EASING_MAP[easing] ?? EASING_MAP.nenBurst : easing;

  return new Promise((resolve) => {
    const startTime = performance.now();
    element.style.transformOrigin = 'center';

    const id = scheduleAnimation(
      (_, timestamp) => {
        const elapsed = timestamp - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const eased = easingFn(progress);
        const s = lerp(from, to, eased);
        element.style.transform = `scale(${s})`;
        return progress < 1;
      },
      { duration, onComplete: resolve }
    );
  });
}

export function popIn(element: HTMLElement, options?: ScaleOptions): Promise<void> {
  return scale(element, { ...options, from: 0.8, to: 1, easing: 'nenBurst' });
}

export function popOut(element: HTMLElement, options?: ScaleOptions): Promise<void> {
  return scale(element, { ...options, from: 1, to: 0.8, easing: 'nenFlow' });
}

// ============================================================================
// COUNT UP
// ============================================================================

export interface CountUpOptions extends AnimationOptions {
  from?: number;
  to: number;
  decimals?: number;
  onUpdate?: (value: number) => void;
}

export function countUp(
  element: HTMLElement,
  options: CountUpOptions
): Promise<void> {
  const {
    from = 0,
    to,
    duration = DESIGN_TOKENS.durations.normal,
    easing = 'nenSettle',
    decimals = 0,
    onUpdate
  } = options;
  const easingFn = typeof easing === 'string' ? EASING_MAP[easing] ?? EASING_MAP.nenSettle : easing;

  return new Promise((resolve) => {
    const startTime = performance.now();

    const id = scheduleAnimation(
      (_, timestamp) => {
        const elapsed = timestamp - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const eased = easingFn(progress);
        const value = lerp(from, to, eased);
        const displayValue = decimals > 0 ? value.toFixed(decimals) : Math.round(value).toString();

        element.textContent = displayValue;
        onUpdate?.(value);
        return progress < 1;
      },
      { duration, onComplete: () => { element.textContent = decimals > 0 ? to.toFixed(decimals) : to.toString(); resolve(); } }
    );
  });
}

// ============================================================================
// TYPEWRITER
// ============================================================================

export interface TypewriterOptions extends AnimationOptions {
  speed?: number; // ms per character
  startDelay?: number;
  cursor?: boolean;
  onComplete?: () => void;
}

export function typewriter(
  element: HTMLElement,
  text: string,
  options: TypewriterOptions = {}
): Promise<void> {
  const { speed = 30, startDelay = 0, cursor = true, onComplete } = options;

  return new Promise((resolve) => {
    let index = 0;
    element.textContent = '';

    const tick = () => {
      if (index <= text.length) {
        const displayText = text.slice(0, index) + (cursor && index < text.length ? '|' : '');
        element.textContent = displayText;
        index++;
        setTimeout(tick, speed + Math.random() * 20);
      } else {
        element.textContent = text;
        onComplete?.();
        resolve();
      }
    };

    setTimeout(tick, startDelay);
  });
}

// ============================================================================
// STAGGER
// ============================================================================

export interface StaggerOptions extends AnimationOptions {
  staggerDelay?: number;
  staggerEasing?: string | EasingFunction;
}

export async function stagger(
  elements: HTMLElement[],
  createAnimation: (element: HTMLElement, index: number) => Promise<void>,
  options: StaggerOptions = {}
): Promise<void> {
  const { staggerDelay = 100, staggerEasing = 'stagger' } = options;
  const easingFn = typeof staggerEasing === 'string' ? EASING_MAP[staggerEasing] ?? EASING_MAP.stagger : staggerEasing;

  const promises = elements.map((element, index) => {
    const delay = index * staggerDelay;
    return new Promise<void>((resolve) => {
      setTimeout(async () => {
        await createAnimation(element, index);
        resolve();
      }, delay);
    });
  });

  await Promise.all(promises);
}

// ============================================================================
// PARTICLE BURST
// ============================================================================

export interface ParticleBurstOptions {
  count?: number;
  colors?: string[];
  spread?: number;
  gravity?: number;
  life?: number;
  size?: { min: number; max: number };
  origin?: { x: number; y: number };
}

export function particleBurst(
  container: HTMLElement,
  options: ParticleBurstOptions = {}
): () => void {
  const {
    count = DESIGN_TOKENS.particles.burst.count,
    colors = DESIGN_TOKENS.particles.burst.colors,
    spread = DESIGN_TOKENS.particles.burst.spread,
    gravity = DESIGN_TOKENS.particles.burst.gravity,
    life = DESIGN_TOKENS.particles.burst.life.max,
    size = DESIGN_TOKENS.particles.burst.size,
    origin,
  } = options;

  const rect = container.getBoundingClientRect();
  const centerX = origin?.x ?? rect.left + rect.width / 2;
  const centerY = origin?.y ?? rect.top + rect.height / 2;

  const particles: Array<{
    x: number;
    y: number;
    vx: number;
    vy: number;
    life: number;
    maxLife: number;
    size: number;
    color: string;
  }> = [];

  for (let i = 0; i < count; i++) {
    const angle = Math.random() * spread - spread / 2;
    const speed = Math.random() * 250 + 50;
    particles.push({
      x: centerX,
      y: centerY,
      vx: Math.cos(angle) * speed,
      vy: Math.sin(angle) * speed,
      life: Math.random() * life * 0.5 + life * 0.5,
      maxLife: life,
      size: Math.random() * (size.max - size.min) + size.min,
      color: colors[Math.floor(Math.random() * colors.length)],
    });
  }

  const canvas = document.createElement('canvas');
  canvas.style.position = 'fixed';
  canvas.style.left = '0';
  canvas.style.top = '0';
  canvas.style.pointerEvents = 'none';
  canvas.style.zIndex = '9999';
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;
  document.body.appendChild(canvas);

  const ctx = canvas.getContext('2d')!;
  let animationId: number;

  const animate = () => {
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    let alive = 0;
    for (const p of particles) {
      if (p.life <= 0) continue;
      alive++;

      const progress = 1 - p.life / p.maxLife;
      const alpha = 1 - progress;

      p.x += p.vx * 0.016;
      p.y += p.vy * 0.016;
      p.vy += gravity * 0.016;
      p.life -= 16;

      ctx.globalAlpha = alpha;
      ctx.fillStyle = p.color;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.size * (1 - progress * 0.5), 0, Math.PI * 2);
      ctx.fill();
    }

    ctx.globalAlpha = 1;

    if (alive > 0) {
      animationId = requestAnimationFrame(animate);
    } else {
      canvas.remove();
    }
  };

  animationId = requestAnimationFrame(animate);

  return () => {
    cancelAnimationFrame(animationId);
    canvas.remove();
  };
}

// ============================================================================
// FOIL SHIMMER (Hunter License effect)
// ============================================================================

export interface FoilShimmerOptions {
  duration?: number;
  intensity?: number;
  color?: string;
}

export function foilShimmer(
  element: HTMLElement,
  options: FoilShimmerOptions = {}
): Promise<void> {
  const { duration = DESIGN_TOKENS.durations.licenseReveal, intensity = 1, color = DESIGN_TOKENS.colors.nenGold } = options;

  return new Promise((resolve) => {
    const startTime = performance.now();
    const originalBg = element.style.background;

    // Create shimmer gradient
    const shimmerGradient = `linear-gradient(
      90deg,
      transparent 0%,
      ${color}40 40%,
      ${color}80 50%,
      ${color}40 60%,
      transparent 100%
    )`;

    element.style.backgroundSize = '200% 100%';
    element.style.backgroundPosition = '-200% 0';

    const id = scheduleAnimation(
      (_, timestamp) => {
        const elapsed = timestamp - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const eased = EASING_MAP.licenseReveal(progress);

        // Move shimmer across element
        const position = -200 + (400 * eased);
        element.style.backgroundPosition = `${position}% 0`;

        return progress < 1;
      },
      {
        duration,
        onComplete: () => {
          element.style.background = originalBg;
          element.style.backgroundSize = '';
          element.style.backgroundPosition = '';
          resolve();
        }
      }
    );
  });
}

// ============================================================================
// ROTATE / FLIP
// ============================================================================

export interface RotateOptions extends AnimationOptions {
  from?: number;
  to?: number;
  axis?: 'x' | 'y' | 'z';
}

export function rotate(
  element: HTMLElement,
  options: RotateOptions = {}
): Promise<void> {
  const { from = 0, to = 180, duration = DESIGN_TOKENS.durations.normal, easing = 'cardFlip', axis = 'y' } = options;
  const easingFn = typeof easing === 'string' ? EASING_MAP[easing] ?? EASING_MAP.cardFlip : easing;

  return new Promise((resolve) => {
    const startTime = performance.now();
    element.style.transformStyle = 'preserve-3d';

    const id = scheduleAnimation(
      (_, timestamp) => {
        const elapsed = timestamp - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const eased = easingFn(progress);
        const deg = lerp(from, to, eased);
        element.style.transform = `rotate${axis.toUpperCase()}(${deg}deg)`;
        return progress < 1;
      },
      { duration, onComplete: resolve }
    );
  });
}

export function flipCard(
  element: HTMLElement,
  frontContent: HTMLElement,
  backContent: HTMLElement,
  options: AnimationOptions = {}
): Promise<void> {
  const { duration = DESIGN_TOKENS.durations.normal, easing = 'cardFlip' } = options;
  const easingFn = typeof easing === 'string' ? EASING_MAP[easing] ?? EASING_MAP.cardFlip : easing;

  return new Promise((resolve) => {
    const startTime = performance.now();
    element.style.perspective = '1000px';
    element.style.transformStyle = 'preserve-3d';

    // Setup front/back
    frontContent.style.position = 'absolute';
    frontContent.style.inset = '0';
    frontContent.style.backfaceVisibility = 'hidden';
    frontContent.style.transform = 'rotateY(0deg)';

    backContent.style.position = 'absolute';
    backContent.style.inset = '0';
    backContent.style.backfaceVisibility = 'hidden';
    backContent.style.transform = 'rotateY(180deg)';

    element.innerHTML = '';
    element.appendChild(frontContent);
    element.appendChild(backContent);

    const id = scheduleAnimation(
      (_, timestamp) => {
        const elapsed = timestamp - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const eased = easingFn(progress);
        const deg = 180 * eased;

        element.style.transform = `rotateY(${deg}deg)`;
        return progress < 1;
      },
      { duration, onComplete: resolve }
    );
  });
}