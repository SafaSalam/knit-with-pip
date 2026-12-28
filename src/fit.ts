/** Scenes are drawn in a 390 by 844 frame. Wide pictures carry on 555 past it on both sides. */
export const WIDE_AT: [number, number, number, number] = [-555, 0, 1500, 846];

export const isWide = (w: number, h: number) => w > 520 && w / 390 > (h / 844) * 1.1;
/** Sideways phones: the words and buttons sit beside the scene instead of on top of it. */
export const isSideways = (w: number, h: number) => h <= 520 && w > 600;

/** Where the scene goes so it covers the window and keeps its subject in view. */
export function sceneFit(w: number, h: number, gather: boolean) {
  const wide = isWide(w, h);
  let s = Math.max(h / 844, w / (wide ? 1500 : 390));
  let middle = w / 2;
  let y = (h - 844 * s) * 0.62;
  if (isSideways(w, h) && !gather) {
    middle = (w - 400) / 2;
    s = Math.max(s, (w - middle) / 750);
    y = Math.max(h - 844 * s, Math.min(0, h * 0.66 - 390 * s));
  }
  if (gather && isSideways(w, h)) {
    s = Math.max(s, Math.min((h - 32) / 490, 0.74));
    middle = w / 2 + 20;
    y = h - 14 - 706 * s;
  } else if (gather) {
    // The scissors' label has to stay clear of the button below it.
    y = Math.max(h - 844 * s, Math.min(y, h - 92 - 706 * s));
  }
  return { s, x: middle - 195 * s, y };
}
