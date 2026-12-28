/** Every picture in src/art, by file name. Wide ones start with `wide/`. */
const files = import.meta.glob<string>('./art/**/*.{webp,png}', { eager: true, query: '?url', import: 'default' });

export const art: Record<string, string> = Object.fromEntries(
  Object.entries(files).map(([path, url]) => [path.replace(/^\.\/art\/|\.\w+$/g, ''), url]),
);

const held = new Map<string, HTMLImageElement>();

/** Fetch what this window size needs early, so a move never flashes blank the first time. */
export function preload(wide: boolean): void {
  const names = Object.keys(art).filter((n) => (n.startsWith('wide/') ? wide : !wide || !art[`wide/${n}`]));
  for (const n of names) {
    if (held.has(n)) continue;
    const img = new Image();
    img.src = art[n];
    held.set(n, img);
  }
  if (wide) void keepWide();
}

/** Phones never need the wide pictures, so they are only kept for offline use on windows that do. */
async function keepWide(): Promise<void> {
  if (!('caches' in globalThis)) return;
  try {
    const urls = Object.keys(art).filter((n) => n.startsWith('wide/')).map((n) => new URL(art[n], location.href).href);
    const cache = await caches.open('wide');
    const kept = (await cache.keys()).map((r) => r.url);
    await Promise.all(kept.filter((u) => !urls.includes(u)).map((u) => cache.delete(u)));
    await Promise.all(urls.filter((u) => !kept.includes(u)).map((u) => cache.add(u)));
  } catch {
    // No room or no network. They still load normally.
  }
}

const retry = (img: HTMLImageElement, n: number) => setTimeout(() => (img.src = img.src.replace(/\?.*$/, '') + `?try=${n}`), 600 * n);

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
      retry(img, n + 1);
    },
    true,
  );
}

/** A picture that has already arrived, so it can be painted without waiting. */
export function ready(name: string): HTMLImageElement | undefined {
  const img = held.get(name);
  return img?.complete && img.naturalWidth ? img : undefined;
}

/** The same retries, for pictures that are painted on a canvas instead of shown on the page. */
export function load(name: string): Promise<HTMLImageElement> {
  return new Promise((done, fail) => {
    const img = new Image();
    let n = 0;
    img.onload = () => {
      held.set(name, img);
      done(img);
    };
    img.onerror = () => (n === 3 ? fail(new Error(`No picture: ${name}`)) : void retry(img, ++n));
    img.src = art[name];
  });
}
