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
