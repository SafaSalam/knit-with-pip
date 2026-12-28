/** Scenes are drawn in a 390 by 844 frame. Wide pictures carry on 555 past it on both sides. */
export const WIDE_AT: [number, number, number, number] = [-555, 0, 1500, 846];
/** The middle of whatever the scene shows. */
const MIDDLE = 425;

export const isWide = (w: number, h: number) => w > 520 && w / 390 > (h / 844) * 1.1;
/** Landscape windows put the picture on the left and the words on the right. The stylesheet has the same rule. */
export const isBeside = (w: number, h: number) => w > 600 && w >= h * 1.2;

/** Where the scene goes so it covers the window with its subject in the clear. */
export function sceneFit(w: number, h: number) {
  let s = Math.max(h / 844, w / (isWide(w, h) ? 1500 : 390));
  if (!isBeside(w, h)) return { s, x: w / 2 - 195 * s, y: (h - 844 * s) * 0.62 };
  // The words take the right part; see .ui in styles.css.
  const middle = (w - Math.max(400, w * 0.42)) / 2;
  s = Math.max(s, (w - middle) / 750);
  return { s, x: middle - 195 * s, y: Math.max(h - 844 * s, Math.min(0, h / 2 - MIDDLE * s)) };
}
