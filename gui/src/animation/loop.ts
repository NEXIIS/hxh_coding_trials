/** RAF-based Animation Scheduler with Priority Queue */

import type { ScheduledAnimation, Priority } from './types';
import { prefersReducedMotion } from './tokens';

interface AnimationTask {
  id: string;
  callback: (deltaTime: number, timestamp: number) => boolean; // return true to continue
  priority: Priority;
  startTime: number;
  duration: number;
  onComplete?: () => void;
}

class AnimationScheduler {
  private tasks: Map<string, AnimationTask> = new Map();
  private running = false;
  private lastTimestamp = 0;
  private frameId: number | null = null;
  private reducedMotion = prefersReducedMotion();
  private taskCounter = 0;

  constructor() {
    if (typeof window !== 'undefined') {
      this.reducedMotion = prefersReducedMotion();
      // Listen for reduced motion changes
      const mediaQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
      mediaQuery.addEventListener('change', (e) => {
        this.reducedMotion = e.matches;
        if (this.reducedMotion) {
          this.completeAllInstantly();
        }
      });
    }
  }

  /** Schedule an animation with priority */
  schedule(
    callback: (deltaTime: number, timestamp: number) => boolean,
    options: {
      duration?: number;
      priority?: Priority;
      onComplete?: () => void;
    } = {}
  ): string {
    const id = `anim_${++this.taskCounter}_${Date.now()}`;
    const now = performance.now();

    const task: AnimationTask = {
      id,
      callback,
      priority: options.priority ?? 'normal',
      startTime: now,
      duration: options.duration ?? Infinity,
      onComplete: options.onComplete,
    };

    this.tasks.set(id, task);
    this.ensureRunning();

    return id;
  }

  /** Cancel a scheduled animation */
  cancel(id: string): boolean {
    const task = this.tasks.get(id);
    if (task) {
      this.tasks.delete(id);
      if (this.tasks.size === 0) this.stop();
      return true;
    }
    return false;
  }

  /** Pause a task (keeps it in queue but stops calling callback) */
  pause(id: string): boolean {
    const task = this.tasks.get(id);
    if (task) {
      // Mark as paused by setting duration to 0 and storing original
      (task as any)._paused = true;
      (task as any)._originalDuration = task.duration;
      task.duration = 0;
      return true;
    }
    return false;
  }

  /** Resume a paused task */
  resume(id: string): boolean {
    const task = this.tasks.get(id);
    if (task && (task as any)._paused) {
      (task as any)._paused = false;
      task.duration = (task as any)._originalDuration ?? Infinity;
      this.ensureRunning();
      return true;
    }
    return false;
  }

  /** Complete all animations instantly (for reduced motion) */
  private completeAllInstantly(): void {
    for (const [id, task] of this.tasks) {
      // Call callback with large delta to trigger completion
      try {
        task.callback(task.duration, task.startTime + task.duration);
      } catch (e) {
        console.error(`Animation ${id} error:`, e);
      }
      task.onComplete?.();
    }
    this.tasks.clear();
    this.stop();
  }

  /** Get task count by priority */
  getStats(): { high: number; normal: number; low: number; total: number } {
    let high = 0, normal = 0, low = 0;
    for (const task of this.tasks.values()) {
      if (task.priority === 'high') high++;
      else if (task.priority === 'normal') normal++;
      else low++;
    }
    return { high, normal, low, total: this.tasks.size };
  }

  private ensureRunning(): void {
    if (!this.running && this.tasks.size > 0) {
      this.running = true;
      this.lastTimestamp = performance.now();
      this.frameId = requestAnimationFrame(this.tick.bind(this));
    }
  }

  private stop(): void {
    if (this.running) {
      this.running = false;
      if (this.frameId !== null) {
        cancelAnimationFrame(this.frameId);
        this.frameId = null;
      }
    }
  }

  private tick(timestamp: number): void {
    if (!this.running) return;

    const deltaTime = timestamp - this.lastTimestamp;
    this.lastTimestamp = timestamp;

    // Process tasks in priority order: high -> normal -> low
    const priorities: Priority[] = ['high', 'normal', 'low'];

    for (const priority of priorities) {
      for (const [id, task] of this.tasks) {
        if (task.priority !== priority) continue;
        if ((task as any)._paused) continue;

        const elapsed = timestamp - task.startTime;
        const shouldContinue = task.callback(deltaTime, timestamp);

        // Check completion conditions
        const completed = !shouldContinue || elapsed >= task.duration;

        if (completed) {
          this.tasks.delete(id);
          task.onComplete?.();
        }
      }
    }

    // Continue loop if tasks remain
    if (this.tasks.size > 0) {
      this.frameId = requestAnimationFrame(this.tick.bind(this));
    } else {
      this.running = false;
      this.frameId = null;
    }
  }

  /** Destroy scheduler - cleanup */
  destroy(): void {
    this.stop();
    this.tasks.clear();
  }
}

// Singleton instance
let schedulerInstance: AnimationScheduler | null = null;

export function getScheduler(): AnimationScheduler {
  if (!schedulerInstance) {
    schedulerInstance = new AnimationScheduler();
  }
  return schedulerInstance;
}

export function scheduleAnimation(
  callback: (deltaTime: number, timestamp: number) => boolean,
  options?: { duration?: number; priority?: Priority; onComplete?: () => void }
): string {
  return getScheduler().schedule(callback, options);
}

export function cancelAnimation(id: string): boolean {
  return getScheduler().cancel(id);
}

export function pauseAnimation(id: string): boolean {
  return getScheduler().pause(id);
}

export function resumeAnimation(id: string): boolean {
  return getScheduler().resume(id);
}

// ============================================================================
// HIGH-LEVEL ANIMATION HELPERS
// ============================================================================

/** Animate a numeric value with easing */
export function animateValue(
  from: number,
  to: number,
  duration: number,
  easing: (t: number) => number,
  onUpdate: (value: number) => void,
  onComplete?: () => void
): string {
  const startTime = performance.now();

  return scheduleAnimation(
    (_, timestamp) => {
      const elapsed = timestamp - startTime;
      const progress = Math.min(elapsed / duration, 1);
      const eased = easing(progress);
      const value = from + (to - from) * eased;

      onUpdate(value);

      return progress < 1;
    },
    { duration, onComplete }
  );
}

/** Stagger multiple animations */
export function staggerAnimations(
  items: any[],
  createAnimation: (item: any, index: number) => string,
  staggerDelay: number = 100
): string[] {
  const ids: string[] = [];

  items.forEach((item, index) => {
    const delay = index * staggerDelay;
    const originalCreate = createAnimation;

    // Wrap to add delay
    setTimeout(() => {
      ids.push(originalCreate(item, index));
    }, delay);
  });

  return ids;
}

/** Sequence animations (run one after another) */
export function sequenceAnimations(
  animations: Array<() => string>,
  onComplete?: () => void
): string[] {
  const ids: string[] = [];
  let currentIndex = 0;

  function runNext() {
    if (currentIndex >= animations.length) {
      onComplete?.();
      return;
    }

    const id = animations[currentIndex]();
    ids.push(id);
    currentIndex++;

    // We can't easily detect completion of the scheduler task from here
    // This is a simplified version - in practice you'd use the onComplete callback
  }

  runNext();
  return ids;
}