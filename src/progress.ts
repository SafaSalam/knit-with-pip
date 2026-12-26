import { LESSONS, lessonById, type LessonId } from './lessons';

export interface Progress {
  v: 1;
  /** How many real ones are made in the current go at each lesson. */
  count: Record<LessonId, number>;
  /** Lessons finished at least once. Starting one again never clears this. */
  done: Record<LessonId, boolean>;
  gathered: boolean;
  sound: boolean;
  pace: number;
}

export const KEY = 'knit-with-pip';
export const TOP_STAGE = 11;

export const fresh = (): Progress => ({
  v: 1,
  count: { slip: 0, cast: 1, knit: 0 },
  done: { slip: false, cast: false, knit: false },
  gathered: false,
  sound: true,
  pace: 1,
});

/**
 * How big Pip's shell is, 0 to 11. One for the slip knot, two while casting on,
 * then one for every knitted row. It never shrinks when a lesson is repeated.
 */
export function shellStage(p: Progress): number {
  const slip = p.done.slip || p.count.slip >= 1 ? 1 : 0;
  const cast = p.done.cast ? 2 : Math.floor(p.count.cast / 6);
  const knit = p.done.knit ? 8 : p.count.knit;
  return Math.min(TOP_STAGE, slip + cast + knit);
}

export function isOpen(p: Progress, id: LessonId): boolean {
  const i = LESSONS.findIndex((l) => l.id === id);
  return i === 0 || p.done[LESSONS[i - 1].id];
}

/** The lesson to put in front of the learner: the first unfinished one, or the last. */
export const currentLesson = (p: Progress): LessonId =>
  (LESSONS.find((l) => !p.done[l.id]) ?? LESSONS[LESSONS.length - 1]).id;

export function addOne(p: Progress, id: LessonId): Progress {
  const goal = lessonById(id).goal;
  return { ...p, count: { ...p.count, [id]: Math.min(goal, p.count[id] + 1) } };
}

export function takeOne(p: Progress, id: LessonId): Progress {
  return { ...p, count: { ...p.count, [id]: Math.max(lessonById(id).start, p.count[id] - 1) } };
}

export const isFull = (p: Progress, id: LessonId) => p.count[id] >= lessonById(id).goal;

export const isStarted = (p: Progress, id: LessonId) => p.count[id] > lessonById(id).start;

export const finish = (p: Progress, id: LessonId): Progress => ({ ...p, done: { ...p.done, [id]: true } });

export const restart = (p: Progress, id: LessonId): Progress => ({ ...p, count: { ...p.count, [id]: lessonById(id).start } });

/** Reads saved progress, and falls back to a fresh start for anything damaged. */
export function parse(raw: string | null): Progress {
  const p = fresh();
  if (!raw) return p;
  let s: any;
  try {
    s = JSON.parse(raw);
  } catch {
    return p;
  }
  if (!s || typeof s !== 'object' || s.v !== 1) return p;
  for (const l of LESSONS) {
    const n = s.count?.[l.id];
    if (Number.isInteger(n)) p.count[l.id] = Math.min(l.goal, Math.max(l.start, n));
    p.done[l.id] = s.done?.[l.id] === true;
  }
  p.gathered = s.gathered === true;
  p.sound = s.sound !== false;
  if ([0, 1, 2].includes(s.pace)) p.pace = s.pace;
  return p;
}

export function load(): Progress {
  try {
    return parse(localStorage.getItem(KEY));
  } catch {
    return fresh();
  }
}

export function save(p: Progress): void {
  try {
    localStorage.setItem(KEY, JSON.stringify(p));
  } catch {
    // Private browsing can refuse storage. The lesson still works, it just won't be remembered.
  }
}
