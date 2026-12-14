/** HxH-Themed Composed Animation Effects */

import {
  fadeIn, fadeOut, slideInFromBottom, slideInFromTop, slideInFromLeft,
  popIn, popOut, countUp, typewriter, particleBurst, foilShimmer, flipCard,
  slide, scale
} from './primitives';
import { DESIGN_TOKENS } from './tokens';
import type {
  NenAuraOptions, LicenseRevealOptions, TrialCardFlipOptions,
  RankUpSequenceOptions, ProgressBurstOptions
} from './types';

// ============================================================================
// NEN AURA - Persistent aura around elements
// ============================================================================

let activeAuras: Map<HTMLElement, () => void> = new Map();

export function nenAura(options: NenAuraOptions): () => void {
  const { element, type = 'ten', intensity = 1, duration } = options;

  if (!element) return () => {};

  // Clean up existing aura on this element
  const existingCleanup = activeAuras.get(element);
  if (existingCleanup) existingCleanup();

  const config = DESIGN_TOKENS.aura[type];
  const canvas = document.createElement('canvas');
  canvas.style.position = 'absolute';
  canvas.style.inset = '0';
  canvas.style.pointerEvents = 'none';
  canvas.style.borderRadius = 'inherit';
  canvas.style.zIndex = '-1';

  element.style.position = 'relative';
  element.appendChild(canvas);

  const ctx = canvas.getContext('2d')!;
  const particles: Array<{
    x: number;
    y: number;
    vx: number;
    vy: number;
    life: number;
    maxLife: number;
    size: number;
    opacity: number;
    angle: number;
  }> = [];

  let animationId: number;
  let lastTime = performance.now();
  let startTime = performance.now();

  const resize = () => {
    const rect = element.getBoundingClientRect();
    canvas.width = rect.width;
    canvas.height = rect.height;
  };
  resize();
  window.addEventListener('resize', resize);

  const animate = (timestamp: number) => {
    const dt = (timestamp - lastTime) / 1000;
    lastTime = timestamp;

    // Check duration
    if (duration && timestamp - startTime > duration) {
      cleanup();
      return;
    }

    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Spawn particles based on aura type
    const spawnRate = config.particleDensity * intensity * dt * 60;
    if (Math.random() < spawnRate) {
      const spawnType = Math.random();
      let x, y, vx, vy, life, size;

      if (spawnType < 0.4) {
        // Bottom rise (main flow)
        x = Math.random() * canvas.width;
        y = canvas.height + 10;
        vx = (Math.random() - 0.5) * 30 * intensity;
        vy = -Math.random() * 60 * intensity - 20;
        life = Math.random() * 3 + 2;
        size = Math.random() * 4 + 2;
      } else if (spawnType < 0.7) {
        // Side drift
        x = Math.random() < 0.5 ? -10 : canvas.width + 10;
        y = Math.random() * canvas.height;
        vx = (x < 0 ? 1 : -1) * Math.random() * 40 * intensity;
        vy = (Math.random() - 0.5) * 20;
        life = Math.random() * 2 + 1;
        size = Math.random() * 3 + 1;
      } else {
        // Center pulse
        x = canvas.width / 2 + (Math.random() - 0.5) * 40;
        y = canvas.height / 2 + (Math.random() - 0.5) * 40;
        vx = (Math.random() - 0.5) * 10;
        vy = (Math.random() - 0.5) * 10;
        life = Math.random() * 1.5 + 0.5;
        size = Math.random() * 6 + 3;
      }

      particles.push({
        x, y, vx, vy,
        life, maxLife: life,
        size,
        opacity: Math.random() * 0.6 * intensity + 0.2,
        angle: Math.random() * Math.PI * 2,
      });
    }

    // Update and draw particles
    for (let i = particles.length - 1; i >= 0; i--) {
      const p = particles[i];
      p.life -= dt;
      if (p.life <= 0) {
        particles.splice(i, 1);
        continue;
      }

      p.x += p.vx * dt;
      p.y += p.vy * dt;

      // Type-specific physics
      if (type === 'ren') {
        p.vy += 30 * dt; // Heavy, aggressive fall
        p.angle += 5 * dt;
      } else if (type === 'zetsu') {
        p.vx *= 0.98; // Fade to nothing
        p.vy *= 0.98;
        p.opacity *= 0.99;
      } else if (type === 'hatsu') {
        p.angle += 2 * dt; // Gentle rotation
        p.vx += Math.sin(timestamp * 0.002) * 10 * dt; // Wave motion
      } else { // ten
        p.vy -= 5 * dt; // Gentle rise
      }

      const alpha = p.opacity * (p.life / p.maxLife) * intensity;
      ctx.globalAlpha = clamp(alpha, 0, 1);
      ctx.fillStyle = config.color;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.size * (0.5 + p.life / p.maxLife * 0.5), 0, Math.PI * 2);
      ctx.fill();
    }

    ctx.globalAlpha = 1;
    animationId = requestAnimationFrame(animate);
  };

  animationId = requestAnimationFrame(animate);

  const cleanup = () => {
    cancelAnimationFrame(animationId);
    window.removeEventListener('resize', resize);
    canvas.remove();
    activeAuras.delete(element);
  };

  activeAuras.set(element, cleanup);
  return cleanup;
}

function clamp(value: number, min: number, max: number): number {
  return Math.max(min, Math.min(max, value));
}

export function stopNenAura(element: HTMLElement): void {
  const cleanup = activeAuras.get(element);
  if (cleanup) cleanup();
}

export function stopAllNenAuras(): void {
  for (const cleanup of activeAuras.values()) {
    cleanup();
  }
  activeAuras.clear();
}

// ============================================================================
// HUNTER LICENSE REVEAL
// ============================================================================

export async function licenseReveal(options: LicenseRevealOptions): Promise<void> {
  const { element, onComplete } = options;

  // Create license card if not exists
  let licenseCard = element.querySelector('.hxh-license-card') as HTMLElement;
  if (!licenseCard) {
    licenseCard = document.createElement('div');
    licenseCard.className = 'hxh-license-card';
    licenseCard.style.cssText = `
      position: absolute;
      inset: 0;
      background: linear-gradient(135deg, #1a1520 0%, #0b1220 100%);
      border: 2px solid ${DESIGN_TOKENS.colors.nenGold};
      border-radius: 8px;
      box-shadow:
        0 0 20px ${DESIGN_TOKENS.colors.nenGold}40,
        inset 0 0 20px ${DESIGN_TOKENS.colors.nenGold}20;
      transform: scale(0.8) rotateX(20deg);
      opacity: 0;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 20px;
    `;

    licenseCard.innerHTML = `
      <div style="
        font-family: 'Georgia', serif;
        color: ${DESIGN_TOKENS.colors.nenGold};
        font-size: 14px;
        letter-spacing: 2px;
        margin-bottom: 8px;
        text-transform: uppercase;
      ">HUNTER LICENSE</div>
      <div style="
        font-family: 'Georgia', serif;
        color: ${DESIGN_TOKENS.colors.text};
        font-size: 24px;
        font-weight: bold;
        text-shadow: 0 0 10px ${DESIGN_TOKENS.colors.nenGold};
      ">★★★</div>
      <div style="
        font-family: 'Courier New', monospace;
        color: ${DESIGN_TOKENS.colors.muted};
        font-size: 11px;
        margin-top: 16px;
        letter-spacing: 1px;
      ">EXAM PASSED</div>
    `;

    element.appendChild(licenseCard);
  }

  element.style.perspective = '1000px';
  element.style.transformStyle = 'preserve-3d';

  // Dramatic entrance sequence
  await Promise.all([
    foilShimmer(licenseCard, { duration: DESIGN_TOKENS.durations.licenseReveal }),
    slideInFromBottom(licenseCard, 0, {
      duration: DESIGN_TOKENS.durations.licenseReveal,
      easing: 'licenseReveal'
    }),
    // Scale from 0.8 to 1 with rotation settle
    new Promise<void>(resolve => {
      const startTime = performance.now();
      const duration = DESIGN_TOKENS.durations.licenseReveal;

      const animate = (timestamp: number) => {
        const elapsed = timestamp - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const eased = progress < 0.5
          ? 4 * progress * progress * progress
          : 1 - Math.pow(-2 * progress + 2, 3) / 2;

        const scale = 0.8 + 0.2 * eased;
        const rotateX = 20 * (1 - eased);
        licenseCard.style.transform = `scale(${scale}) rotateX(${rotateX}deg)`;
        licenseCard.style.opacity = String(eased);

        if (progress < 1) {
          requestAnimationFrame(animate);
        } else {
          resolve();
        }
      };
      requestAnimationFrame(animate);
    }),
  ]);

  // Particle burst on reveal
  particleBurst(licenseCard, {
    count: 60,
    colors: ['#d4a24e', '#f0d8a8', '#fff8e8', '#fff'],
    spread: Math.PI,
    gravity: -20,
    life: 2000,
    size: { min: 3, max: 10 },
  });

  onComplete?.();
}

// ============================================================================
// TRIAL CARD FLIP
// ============================================================================

export async function trialCardFlip(options: TrialCardFlipOptions): Promise<void> {
  const { element, frontContent, backContent, onFlip } = options;

  element.style.perspective = '1000px';
  element.style.transformStyle = 'preserve-3d';

  // Create front/back elements
  const front = document.createElement('div');
  front.style.cssText = `
    position: absolute; inset: 0; backface-visibility: hidden;
    transform: rotateY(0deg); display: flex; align-items: center; justify-content: center;
    background: var(--panel); border: 1px solid var(--border); border-radius: 8px;
    padding: 16px; color: var(--text);
  `;
  front.appendChild(frontContent instanceof HTMLElement ? frontContent : createTextNode(frontContent));

  const back = document.createElement('div');
  back.style.cssText = `
    position: absolute; inset: 0; backface-visibility: hidden;
    transform: rotateY(180deg); display: flex; align-items: center; justify-content: center;
    background: linear-gradient(135deg, var(--panel) 0%, var(--bg) 100%);
    border: 1px solid var(--gold); border-radius: 8px; padding: 16px; color: var(--text);
  `;
  back.appendChild(backContent instanceof HTMLElement ? backContent : createTextNode(backContent));

  element.innerHTML = '';
  element.appendChild(front);
  element.appendChild(back);

  const duration = DESIGN_TOKENS.durations.normal;
  const startTime = performance.now();

  await new Promise<void>(resolve => {
    const animate = (timestamp: number) => {
      const elapsed = timestamp - startTime;
      const progress = Math.min(elapsed / duration, 1);
      const eased = progress < 0.5
        ? 8 * progress * progress * progress * progress
        : 1 - Math.pow(-2 * progress + 2, 4) / 2;

      const deg = 180 * eased;
      element.style.transform = `rotateY(${deg}deg)`;

      if (progress === 0.5 && !onFlipCalled) {
        onFlipCalled = true;
        onFlip?.();
      }

      if (progress < 1) {
        requestAnimationFrame(animate);
      } else {
        resolve();
      }
    };

    let onFlipCalled = false;
    requestAnimationFrame(animate);
  });
}

function createTextNode(content: any): HTMLElement {
  const div = document.createElement('div');
  div.textContent = String(content);
  return div;
}

// ============================================================================
// RANK UP SEQUENCE
// ============================================================================

export async function rankUpSequence(options: RankUpSequenceOptions): Promise<void> {
  const { element, oldRank, newRank, onComplete } = options;

  const container = document.createElement('div');
  container.style.cssText = `
    position: fixed;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 10000;
    pointer-events: none;
    background: rgba(11, 18, 32, 0.9);
  `;

  const card = document.createElement('div');
  card.style.cssText = `
    background: var(--panel);
    border: 2px solid ${DESIGN_TOKENS.colors.nenGold};
    border-radius: 16px;
    padding: 48px 64px;
    text-align: center;
    box-shadow: 0 0 60px ${DESIGN_TOKENS.colors.nenGold}40;
    transform: scale(0.7);
    opacity: 0;
  `;

  card.innerHTML = `
    <div style="
      font-family: Georgia, serif;
      color: ${DESIGN_TOKENS.colors.nenGold};
      font-size: 32px;
      margin-bottom: 16px;
      letter-spacing: 2px;
    ">RANK UP</div>
    <div style="
      font-family: Georgia, serif;
      color: var(--text);
      font-size: 24px;
      margin-bottom: 8px;
    ">${oldRank}</div>
    <div style="
      color: ${DESIGN_TOKENS.colors.nenGold};
      font-family: Courier New, monospace;
      font-size: 18px;
      margin: 16px 0;
    ">→</div>
    <div style="
      font-family: Georgia, serif;
      color: ${DESIGN_TOKENS.colors.nenGold};
      font-size: 36px;
      font-weight: bold;
      text-shadow: 0 0 20px ${DESIGN_TOKENS.colors.nenGold};
    ">${newRank}</div>
  `;

  container.appendChild(card);
  document.body.appendChild(container);

  // Sequence: scale in -> foil shimmer -> particle burst -> hold -> fade out
  await popIn(card, { duration: 600, easing: 'nenBurst' });
  await foilShimmer(card, { duration: 1000 });

  particleBurst(card, {
    count: 80,
    colors: ['#d4a24e', '#f0d8a8', '#fff8e8', '#6fae7a'],
    spread: Math.PI * 2,
    gravity: -30,
    life: 2500,
    size: { min: 4, max: 12 },
  });

  // Hold for dramatic effect
  await new Promise(r => setTimeout(r, 1500));

  await Promise.all([
    fadeOut(card, { duration: 500, easing: 'nenFlow' }),
    scale(card, { from: 1, to: 0.9, duration: 500, easing: 'nenFlow' }),
  ]);

  container.remove();
  onComplete?.();
}

// ============================================================================
// PROGRESS BURST (XP/Level/Achievement)
// ============================================================================

export function progressBurst(options: ProgressBurstOptions): void {
  const { element, amount, type = 'xp' } = options;

  const colors = type === 'xp'
    ? ['#d4a24e', '#f0d8a8', '#fff8e8']
    : type === 'level'
      ? ['#6fae7a', '#8fe8a8', '#d4a24e']
      : ['#a87ac9', '#c9a8e8', '#d4a24e'];

  const label = type === 'xp' ? `+${amount} XP` : type === 'level' ? `LEVEL ${amount}` : `ACHIEVEMENT`;

  // Create floating label
  const labelEl = document.createElement('div');
  labelEl.textContent = label;
  labelEl.style.cssText = `
    position: absolute;
    left: 50%;
    top: 50%;
    transform: translate(-50%, -50%);
    font-family: 'Courier New', monospace;
    font-size: 18px;
    font-weight: bold;
    color: ${colors[0]};
    text-shadow: 0 0 10px ${colors[0]};
    pointer-events: none;
    z-index: 100;
    opacity: 0;
  `;

  element.style.position = 'relative';
  element.appendChild(labelEl);

  // Animate label
  slideInFromBottom(labelEl, 30, { duration: 400, easing: 'nenBurst' });
  setTimeout(() => {
    fadeOut(labelEl, { duration: 400, easing: 'nenFlow' }).then(() => labelEl.remove());
  }, 1500);

  // Particle burst
  particleBurst(element, {
    count: type === 'level' ? 60 : 30,
    colors,
    spread: Math.PI * 1.5,
    gravity: type === 'level' ? -40 : -10,
    life: type === 'level' ? 2000 : 1200,
    size: { min: 3, max: type === 'level' ? 12 : 8 },
  });

  // Screen shake for level up
  if (type === 'level') {
    shakeScreen(200, 4);
  }
}

function shakeScreen(duration: number, intensity: number): void {
  const startTime = performance.now();
  const originalTransform = document.body.style.transform;

  const animate = (timestamp: number) => {
    const elapsed = timestamp - startTime;
    const progress = Math.min(elapsed / duration, 1);
    const eased = 1 - progress;
    const x = (Math.random() - 0.5) * intensity * eased;
    const y = (Math.random() - 0.5) * intensity * eased;
    document.body.style.transform = `translate(${x}px, ${y}px)`;

    if (progress < 1) {
      requestAnimationFrame(animate);
    } else {
      document.body.style.transform = originalTransform;
    }
  };

  requestAnimationFrame(animate);
}

// ============================================================================
// ONBOARDING FLOW ANIMATIONS
// ============================================================================

export async function onboardingStepTransition(
  fromElement: HTMLElement,
  toElement: HTMLElement,
  direction: 'forward' | 'backward' = 'forward'
): Promise<void> {
  const distance = direction === 'forward' ? 50 : -50;

  await Promise.all([
    slide(fromElement, {
      from: { x: 0, y: 0 },
      to: { x: -distance, y: 0 },
      duration: 300,
      easing: 'nenFlow'
    }),
    fadeOut(fromElement, { duration: 200 }),
    slide(toElement, {
      from: { x: distance, y: 0 },
      to: { x: 0, y: 0 },
      duration: 300,
      easing: 'nenSettle'
    }),
    fadeIn(toElement, { duration: 200, delay: 100 }),
  ]);
}

export function onboardingNenTypeReveal(element: HTMLElement, nenType: string): Promise<void> {
  const colors: Record<string, string> = {
    enhancement: '#c96a5a',    // Ren - red
    emission: '#d4a24e',       // Gold
    manipulation: '#5a9fc9',   // Zetsu - blue
    transmutation: '#a87ac9',  // Hatsu - purple
    conjuration: '#6fae7a',    // Ten - green
    specialization: '#e87ac9', // Pink
  };

  const color = colors[nenType.toLowerCase()] || DESIGN_TOKENS.colors.nenGold;

  // Create type badge
  const badge = document.createElement('div');
  badge.textContent = nenType.toUpperCase();
  badge.style.cssText = `
    position: absolute;
    top: -20px;
    left: 50%;
    transform: translateX(-50%) scale(0);
    background: ${color}20;
    border: 2px solid ${color};
    color: ${color};
    padding: 8px 24px;
    border-radius: 20px;
    font-family: 'Courier New', monospace;
    font-size: 12px;
    font-weight: bold;
    letter-spacing: 2px;
    white-space: nowrap;
  `;

  element.style.position = 'relative';
  element.appendChild(badge);

  return popIn(badge, {
    from: 0,
    to: 1,
    duration: 500,
    easing: 'nenBurst'
  });
}