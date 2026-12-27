import { describe, expect, it } from 'vitest';
import { addOne, currentLesson, finish, fresh, isFull, isOpen, parse, restart, shellStage, takeOne, CROWN_STAGE, FRIEND_STAGE, nextLesson, TOP_STAGE } from './progress';
import { lessonById, LESSONS, rowMoves, type LessonId } from './lessons';

const times = (p: ReturnType<typeof fresh>, id: LessonId, n: number) => {
  for (let i = 0; i < n; i++) p = addOne(p, id);
  return p;
};

describe('Pip’s shell', () => {
  it('starts as a baby shell and is full size with a crown and a friend when every lesson is finished', () => {
    let p = fresh();
    expect(shellStage(p)).toBe(0);
    for (const l of LESSONS) p = finish(times(p, l.id, l.goal), l.id);
    expect(shellStage(p)).toBe(FRIEND_STAGE);
  });

  it('grows once for the knot, at 6 and 12 stitches, and with every row', () => {
    let p = finish(times(fresh(), 'slip', 1), 'slip');
    expect(shellStage(p)).toBe(1);
    expect(shellStage(times(p, 'cast', 4))).toBe(1);
    expect(shellStage(times(p, 'cast', 5))).toBe(2);
    p = finish(times(p, 'cast', 11), 'cast');
    for (let r = 1; r <= 8; r++) {
      p = addOne(p, 'knit');
      expect(shellStage(p)).toBe(3 + r);
    }
  });

  it('gives the crown only for the last stitch cast off', () => {
    let p = fresh();
    for (const id of ['slip', 'cast', 'knit'] as const) p = finish(p, id);
    expect(shellStage(times(p, 'off', 11))).toBe(TOP_STAGE);
    expect(shellStage(times(p, 'off', 12))).toBe(CROWN_STAGE);
  });

  it('does not shrink when a finished lesson is started again', () => {
    const p = finish(times(fresh(), 'slip', 1), 'slip');
    expect(shellStage(restart(p, 'slip'))).toBe(1);
  });
});

describe('counting', () => {
  it('starts from the slip knot and stops at the goal', () => {
    expect(takeOne(fresh(), 'cast').count.cast).toBe(1);
    const p = times(fresh(), 'cast', 40);
    expect(p.count.cast).toBe(12);
    expect(isFull(p, 'cast')).toBe(true);
    expect(isFull(takeOne(p, 'cast'), 'cast')).toBe(false);
  });
});

describe('lesson order', () => {
  it('opens each lesson after the one before it', () => {
    let p = fresh();
    expect([isOpen(p, 'slip'), isOpen(p, 'cast'), isOpen(p, 'knit')]).toEqual([true, false, false]);
    p = finish(p, 'slip');
    expect(currentLesson(p)).toBe('cast');
    expect(isOpen(p, 'knit')).toBe(false);
  });

  it('offers a repeat in progress, or a new slip knot, once everything is done', () => {
    let p = fresh();
    for (const l of LESSONS) p = finish(times(p, l.id, l.goal), l.id);
    expect(currentLesson(p)).toBe('slip');
    expect(currentLesson(addOne(restart(p, 'knit'), 'knit'))).toBe('knit');
  });
});

describe('what comes next', () => {
  const upTo = (...ids: LessonId[]) => ids.reduce((p, id) => finish(times(p, id, lessonById(id).goal), id), fresh());

  it('goes in order the first time', () => {
    expect(nextLesson(upTo('slip'), 'slip')).toBe('cast');
    expect(nextLesson(upTo('slip', 'cast'), 'cast')).toBe('knit');
    expect(nextLesson(upTo('slip', 'cast', 'knit', 'off'), 'off')).toBe('purl');
  });

  it('goes from new cast on stitches to purling, then casts that piece off', () => {
    const p = upTo('slip', 'cast', 'knit', 'off');
    expect(nextLesson(p, 'cast')).toBe('purl');
    expect(nextLesson(finish(p, 'purl'), 'purl')).toBe('off');
    expect(nextLesson(finish(p, 'purl'), 'off')).toBeUndefined();
    expect(nextLesson(finish(p, 'purl'), 'cast')).toBe('knit');
  });
});

describe('knit and purl rows', () => {
  it('take turns, starting with knit', () => {
    const purl = lessonById('purl');
    expect([1, 2, 3, 8].map((r) => rowMoves(purl, r).name)).toEqual(['knit', 'purl', 'knit', 'purl']);
    expect(rowMoves(lessonById('knit'), 2).name).toBe('knit');
  });
});

describe('saved progress', () => {
  it('survives a round trip', () => {
    const p = { ...finish(times(fresh(), 'slip', 1), 'slip'), gathered: true, pace: 2, sound: false };
    expect(parse(JSON.stringify(p))).toEqual(p);
  });

  it('keeps progress saved before casting off existed', () => {
    const p = parse('{"v":1,"count":{"slip":1,"cast":12,"knit":8},"done":{"slip":true,"cast":true,"knit":true},"gathered":true}');
    expect(shellStage(p)).toBe(TOP_STAGE);
    expect(currentLesson(p)).toBe('off');
    expect(p.count.off).toBe(0);
  });

  it('ignores damaged or impossible values', () => {
    expect(parse('{oops')).toEqual(fresh());
    expect(parse('null')).toEqual(fresh());
    expect(parse('{"v":9}')).toEqual(fresh());
    const p = parse('{"v":1,"count":{"slip":-4,"cast":900,"knit":"x"},"pace":7}');
    expect(p.count).toEqual({ slip: 0, cast: 12, knit: 0, off: 0, purl: 0 });
    expect(p.pace).toBe(1);
  });
});
