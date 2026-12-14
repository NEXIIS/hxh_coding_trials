/** React hooks for HxH animation system */

import { useCallback, useEffect, useRef, useState } from 'react';
import { scheduleAnimation, cancelAnimation } from './loop';
import { DESIGN_TOKENS, EASING_MAP } from './tokens';
import type { AnimationOptions, Keyframe, UseAnimationReturn, UseStaggerReturn } from './types';

// ============================================================================
// REDUCED MOTION HOOK
// ============================================================================

export function useReducedMotion(): boolean {
  const [reduced, setReduced] = useState(() => {
    if (typeof window === 'undefined') return false;
    return window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  });

  useEffect(() => {
    if (typeof window === 'undefined') return;
    const mediaQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
    const handler = (e: MediaQueryListEvent) => setReduced(e.matches);
    mediaQuery.addEventListener('change', handler);
    return () => mediaQuery.removeEventListener('change', handler);
  }, []);

  return reduced;
}

// ============================================================================
// CORE ANIMATION HOOK
// ============================================================================

export function useAnimation(): UseAnimationReturn {
  const reducedMotion = useReducedMotion();
  const [progress, setProgress] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const currentId = useRef<string | null>(null);
  const resolveRef = useRef<(() => void) | null>(null);

  const play = useCallback(
    (keyframes: Keyframe[], options: AnimationOptions = {}): Promise<void> => {
      return new Promise((resolve) => {
        if (reducedMotion) {
          // Instant completion for reduced motion
          setProgress(1);
          setIsPlaying(false);
          resolve();
          return;
        }

        const { duration = DESIGN_TOKENS.durations.normal, easing = 'nenFlow', delay = 0 } = options;
        const easingFn = typeof easing === 'string' ? EASING_MAP[easing] ?? EASING_MAP.nenFlow : easing;

        setIsPlaying(true);
        setProgress(0);
        resolveRef.current = resolve;

        const startTime = performance.now() + delay;
        let completed = false;

        currentId.current = scheduleAnimation(
          (_, timestamp) => {
            if (timestamp < startTime) return true;

            const elapsed = timestamp - startTime;
            const prog = Math.min(elapsed / duration, 1);
            const eased = easingFn(prog);

            setProgress(eased);

            if (prog >= 1) {
              completed = true;
              setIsPlaying(false);
              setProgress(1);
              resolveRef.current?.();
              resolveRef.current = null;
              return false;
            }
            return true;
          },
          { duration: duration + delay, onComplete: () => { if (!completed) resolve(); } }
        );
      });
    },
    [reducedMotion]
  );

  const pause = useCallback(() => {
    if (currentId.current) {
      cancelAnimation(currentId.current);
      setIsPlaying(false);
    }
  }, []);

  const resume = useCallback(() => {
    // Would need to store keyframes/options to resume properly
    // Simplified: just restart
    setIsPlaying(true);
  }, []);

  const cancel = useCallback(() => {
    if (currentId.current) {
      cancelAnimation(currentId.current);
      currentId.current = null;
      setIsPlaying(false);
      setProgress(0);
      resolveRef.current?.();
      resolveRef.current = null;
    }
  }, []);

  return { play, pause, resume, cancel, progress, isPlaying };
}

// ============================================================================
// STAGGER HOOK
// ============================================================================

export function useStagger(): UseStaggerReturn {
  const reducedMotion = useReducedMotion();

  const stagger = useCallback(
    async (items: any[], keyframes: Keyframe[], options: AnimationOptions = {}): Promise<void> => {
      if (reducedMotion) return;

      const { duration = DESIGN_TOKENS.durations.normal, easing = 'stagger', staggerDelay = 100 } = options;
      const easingFn = typeof easing === 'string' ? EASING_MAP[easing] ?? EASING_MAP.stagger : easing;

      const promises = items.map((_, index) => {
        return new Promise<void>((resolve) => {
          setTimeout(() => {
            const startTime = performance.now();
            scheduleAnimation(
              (_, timestamp) => {
                const elapsed = timestamp - startTime;
                const prog = Math.min(elapsed / duration, 1);
                const eased = easingFn(prog);
                if (prog >= 1) {
                  resolve();
                  return false;
                }
                return true;
              },
              { duration }
            );
          }, index * staggerDelay);
        });
      });

      await Promise.all(promises);
    },
    [reducedMotion]
  );

  return { stagger };
}

// ============================================================================
// SPECIALIZED HOOKS
// ============================================================================

/** Hook for count-up animations (XP, progress numbers) */
export function useCountUp(endValue: number, options: { duration?: number; easing?: string } = {}) {
  const [value, setValue] = useState(0);
  const { play } = useAnimation();
  const reducedMotion = useReducedMotion();

  useEffect(() => {
    if (reducedMotion) {
      setValue(endValue);
      return;
    }

    const { duration = DESIGN_TOKENS.durations.normal, easing = 'nenSettle' } = options;
    const easingFn = EASING_MAP[easing] ?? EASING_MAP.nenSettle;
    const startTime = performance.now();

    const id = scheduleAnimation(
      (_, timestamp) => {
        const elapsed = timestamp - startTime;
        const prog = Math.min(elapsed / duration, 1);
        const eased = easingFn(prog);
        const current = Math.round(eased * endValue);
        setValue(current);
        return prog < 1;
      },
      { duration }
    );

    return () => { cancelAnimation(id); };
  }, [endValue, options.duration, options.easing, reducedMotion]);

  return value;
}

/** Hook for typewriter effect */
export function useTypewriter(text: string, options: { speed?: number; startDelay?: number } = {}) {
  const [displayText, setDisplayText] = useState('');
  const [isComplete, setIsComplete] = useState(false);
  const reducedMotion = useReducedMotion();

  useEffect(() => {
    if (reducedMotion) {
      setDisplayText(text);
      setIsComplete(true);
      return;
    }

    const { speed = 30, startDelay = 0 } = options;
    let index = 0;
    let timeoutId: number;

    const tick = () => {
      if (index <= text.length) {
        setDisplayText(text.slice(0, index));
        index++;
        timeoutId = window.setTimeout(tick, speed + Math.random() * 20);
      } else {
        setIsComplete(true);
      }
    };

    timeoutId = window.setTimeout(tick, startDelay);
    return () => window.clearTimeout(timeoutId);
  }, [text, options.speed, options.startDelay, reducedMotion]);

  return { displayText, isComplete };
}

/** Hook for particle effects */
export function useParticles() {
  const reducedMotion = useReducedMotion();

  const emit = useCallback((
    element: HTMLElement,
    config: {
      count?: number;
      colors?: string[];
      spread?: number;
      gravity?: number;
      life?: number;
      size?: { min: number; max: number };
    } = {}
  ) => {
    if (reducedMotion) return;

    const {
      count = DESIGN_TOKENS.particles.burst.count,
      colors = DESIGN_TOKENS.particles.burst.colors,
      spread = DESIGN_TOKENS.particles.burst.spread,
      gravity = DESIGN_TOKENS.particles.burst.gravity,
      life = DESIGN_TOKENS.particles.burst.life.max,
      size = DESIGN_TOKENS.particles.burst.size,
    } = config;

    const rect = element.getBoundingClientRect();
    const centerX = rect.left + rect.width / 2;
    const centerY = rect.top + rect.height / 2;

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
      const speed = Math.random() * 200 + 50;
      particles.push({
        x: centerX,
        y: centerY,
        vx: Math.cos(angle) * speed,
        vy: Math.sin(angle) * speed,
        life: Math.random() * life + life * 0.5,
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

    const animate = (timestamp: number) => {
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
  }, [reducedMotion]);

  return { emit };
}

/** Hook for aura effect (persistent particle field) */
export function useAura(type: 'ten' | 'ren' | 'zetsu' | 'hatsu' = 'ten') {
  const reducedMotion = useReducedMotion();
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const animationIdRef = useRef<number | null>(null);

  const start = useCallback((element: HTMLElement) => {
    if (reducedMotion) return () => {};

    const config = DESIGN_TOKENS.aura[type];
    const canvas = document.createElement('canvas');
    canvas.style.position = 'absolute';
    canvas.style.inset = '0';
    canvas.style.pointerEvents = 'none';
    canvas.style.borderRadius = 'inherit';
    element.style.position = 'relative';
    element.appendChild(canvas);
    canvasRef.current = canvas;

    const ctx = canvas.getContext('2d')!;
    const particles: Array<{
      x: number;
      y: number;
      vx: number;
      vy: number;
      life: number;
      size: number;
      opacity: number;
    }> = [];

    const resize = () => {
      const rect = element.getBoundingClientRect();
      canvas.width = rect.width;
      canvas.height = rect.height;
    };
    resize();
    window.addEventListener('resize', resize);

    let lastTime = performance.now();
    const animate = (timestamp: number) => {
      const dt = (timestamp - lastTime) / 1000;
      lastTime = timestamp;

      ctx.clearRect(0, 0, canvas.width, canvas.height);

      // Spawn new particles
      if (Math.random() < config.particleDensity * dt * 60) {
        particles.push({
          x: Math.random() * canvas.width,
          y: canvas.height + 10,
          vx: (Math.random() - 0.5) * 20,
          vy: -Math.random() * 50 - 20,
          life: Math.random() * 3 + 2,
          size: Math.random() * 4 + 2,
          opacity: Math.random() * 0.5 + 0.2,
        });
      }

      // Update and draw
      for (let i = particles.length - 1; i >= 0; i--) {
        const p = particles[i];
        p.life -= dt;
        if (p.life <= 0) {
          particles.splice(i, 1);
          continue;
        }

        p.x += p.vx * dt;
        p.y += p.vy * dt;
        p.vy += 10 * dt; // gentle gravity

        const alpha = p.opacity * (p.life / 3);
        ctx.globalAlpha = alpha;
        ctx.fillStyle = config.color;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
        ctx.fill();
      }

      ctx.globalAlpha = 1;
      animationIdRef.current = requestAnimationFrame(animate);
    };

    animationIdRef.current = requestAnimationFrame(animate);

    return () => {
      cancelAnimationFrame(animationIdRef.current!);
      window.removeEventListener('resize', resize);
      canvas.remove();
    };
  }, [type, reducedMotion]);

  return { start };
}