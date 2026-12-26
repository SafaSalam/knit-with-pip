/** Every picture in src/art, by file name. */
const files = import.meta.glob<string>('./art/*.{webp,png}', { eager: true, query: '?url', import: 'default' });

export const art: Record<string, string> = Object.fromEntries(
  Object.entries(files).map(([path, url]) => [path.replace(/^.*\/|\.\w+$/g, ''), url]),
);

const held: HTMLImageElement[] = [];

/** Fetch everything early so a move never flashes blank the first time. */
export function preload(): void {
  for (const url of Object.values(art)) {
    const img = new Image();
    img.src = url;
    held.push(img);
  }
}

/** A picture that fails to download gets three more tries, a little further apart each time. */
export function retryPictures(): void {
  const tries = new WeakMap<HTMLImageElement, number>();
  addEventListener(
    'error',
    (e) => {
      const img = e.target;
      if (!(img instanceof HTMLImageElement) || !img.src.includes('/assets/')) return;
      const n = tries.get(img) ?? 0;
      if (n === 3) return;
      tries.set(img, n + 1);
      setTimeout(() => (img.src = img.src.replace(/\?.*$/, '') + `?try=${n + 1}`), 600 * (n + 1));
    },
    true,
  );
}
