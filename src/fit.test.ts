import { describe, expect, it } from 'vitest';
import { isWide, sceneFit, WIDE_AT } from './fit';

describe('fitting the scene', () => {
  const sizes = [[320, 568], [390, 664], [390, 844], [430, 932], [600, 960], [768, 1024], [667, 375], [932, 430], [1280, 640], [1920, 950], [2560, 1080]];
  it.each(sizes)('leaves no gap at %i by %i', (w, h) => {
    for (const gather of [false, true]) {
      const { s, x, y } = sceneFit(w, h, gather);
      const [left, , width] = isWide(w, h) ? WIDE_AT : [0, 0, 390];
      expect(x + left * s).toBeLessThanOrEqual(0.01);
      expect(x + (left + width) * s).toBeGreaterThanOrEqual(w - 0.01);
      expect(y).toBeLessThanOrEqual(0.01);
      expect(y + 844 * s).toBeGreaterThanOrEqual(h - 0.01);
    }
  });
});
