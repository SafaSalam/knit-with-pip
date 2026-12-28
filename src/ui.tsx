import type { ComponentChildren } from 'preact';
import { useEffect, useLayoutEffect, useRef } from 'preact/hooks';
import { art, load, ready } from './art';
import sheetList from './art/sheets.json';
import { WIDE_AT } from './fit';

/** Where each sheet of frames sits in the scene, how many frames it has, and how many are in a row. */
type Sheet = [x: number, y: number, w: number, h: number, frames: number, across: number];
const sheets = sheetList as unknown as Record<string, Sheet>;
/** How long one move takes to play, in milliseconds. */
const MOVE_MS = 1000;

/** Plays one move and stops on its last frame. Pictures with one frame sway instead. */
export function Play({ name, wide, again }: { name: string; wide: boolean; again?: unknown }) {
  const ref = useRef<HTMLCanvasElement>(null);
  const file = wide ? `wide/${name}` : name;
  const [x, y, w, h, frames, across] = sheets[file];
  useLayoutEffect(() => {
    let over = false;
    let next = 0;
    const el = ref.current!;
    delete el.dataset.ready;
    const paint = (img: HTMLImageElement) => {
      if (over) return;
      const fw = img.naturalWidth / across;
      const fh = img.naturalHeight / Math.ceil(frames / across);
      el.width = fw;
      el.height = fh;
      const g = el.getContext('2d')!;
      const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
      const begin = performance.now();
      let shown = -1;
      const draw = () => {
        if (over) return;
        const f = still ? frames - 1 : Math.min(frames - 1, Math.floor(((performance.now() - begin) / MOVE_MS) * frames));
        if (f !== shown) {
          g.clearRect(0, 0, fw, fh);
          g.drawImage(img, (f % across) * fw, Math.floor(f / across) * fh, fw, fh, 0, 0, fw, fh);
          shown = f;
          el.dataset.ready = String(f);
        }
        if (f < frames - 1) next = requestAnimationFrame(draw);
      };
      draw();
    };
    const img = ready(file);
    if (img) paint(img);
    else {
      el.width = el.width; // Wipe the last move instead of stretching it to the new shape.
      load(file).then(paint, () => {}); // Without it, the words still explain the move.
    }
    return () => {
      over = true;
      cancelAnimationFrame(next);
    };
  }, [file, again]);
  return <canvas ref={ref} class={`play${frames === 1 ? ' sway' : ''}`} style={{ left: `${x}px`, top: `${y}px`, width: `${w}px`, height: `${h}px` }} />;
}

/** One piece of Pip. The numbers are where it was cut from, three scene pixels to each. */
const Piece = ({ name, at: [x, y, x2, y2], class: c }: { name: string; at: number[]; class?: string }) => (
  <img src={art[name]} alt="" class={`piece ${c ?? ''}`} style={{ left: `${x * 3}px`, top: `${y * 3}px`, width: `${(x2 - x) * 3}px`, height: `${(y2 - y) * 3}px` }} />
);

/** Pip at home. The body is part of the room; everything that moves is its own piece. */
export function Pip(p: { stage: number; wide: boolean; happy: boolean; crown: boolean; friend: boolean }) {
  const [x, y, w, h] = p.wide ? WIDE_AT : [0, 0, 390, 846];
  const shell = Math.min(p.stage, 11);
  return (
    <>
      <img class="room" src={art[p.wide ? 'wide/room' : 'room']} alt="" style={{ left: `${x}px`, top: `${y}px`, width: `${w}px`, height: `${h}px` }} />
      <Piece key={`shell${shell}`} name={`shell${shell}`} at={[26, 96, 92, 180]} class="shell" />
      <div class="head">
        <Piece name="fl" at={[74, 96, 98, 132]} class="feeler" />
        <Piece name="fr" at={[94, 96, 122, 132]} class="feeler two" />
        <Piece name="head" at={[74, 112, 122, 176]} />
        {p.crown && <Piece name="crown" at={[78, 104, 120, 132]} class="crown" />}
        <Piece name="eyes" at={[80, 130, 120, 162]} class={p.happy ? 'gone' : 'eyes'} />
        <Piece name="happy" at={[80, 130, 120, 162]} class={p.happy ? '' : 'gone'} />
        <Piece name="bow" at={[74, 146, 118, 178]} />
      </div>
      {p.friend && <Piece name="friend" at={[65, 147, 123, 207]} class="friend" />}
    </>
  );
}

/** A tiny ball of yarn. `colour` picks one of the six shell colours, repeating; without it the yarn is cream. */
export const Pearl = ({ full, big, colour }: { full: boolean; big?: boolean; colour?: number }) =>
  full ? <img class="pearl" src={art[`ball${colour === undefined ? 6 : colour % 6}`]} width={big ? 38 : 26} height={big ? 38 : 26} alt="" /> : <span class="pearl ring" />;

export function Beads({ n, of, label }: { n: number; of: number; label: string }) {
  return (
    <div class={`beads${of > 8 ? ' many' : ''}`} role="img" aria-label={label}>
      {Array.from({ length: of }, (_, i) => (
        <Pearl key={i} full={i < n} colour={i} />
      ))}
    </div>
  );
}

export function Title(p: { name: string; text: string; sub: string; word?: boolean }) {
  const ref = useRef<HTMLHeadingElement>(null);
  useEffect(() => ref.current?.focus({ preventScroll: true }), [p.word ? '' : p.name]);
  return (
    <header class={`title${p.word ? ' word' : ''}`}>
      <h1 ref={ref} tabIndex={-1} aria-live={p.word ? 'polite' : undefined}>
        {p.text}
      </h1>
      <p>{p.sub}</p>
    </header>
  );
}

export const Panel = ({ children }: { children: ComponentChildren }) => <section class="panel">{children}</section>;

export function Choices(p: { label: string; items: string[]; value: number; pick: (i: number) => void }) {
  return (
    <div class="choices" role="group" aria-label={p.label}>
      {p.items.map((t, i) => (
        <button key={t} aria-pressed={i === p.value} onClick={() => p.pick(i)}>
          <span class="spot">
            {i === p.value ? (
              <span class="halo">
                <Pearl full big />
              </span>
            ) : (
              <Pearl full />
            )}
          </span>
          {t}
        </button>
      ))}
    </div>
  );
}

const ICONS = {
  back: 'M14.5 5.5 8 12l6.5 6.5',
  up: 'm6 14.5 6-6 6 6',
  sound: 'M4 9.5v5h3.5L12 18.5v-13L7.5 9.5zM15.5 9.2a4 4 0 0 1 0 5.6M18 6.5a7.8 7.8 0 0 1 0 11',
  mute: 'M4 9.5v5h3.5L12 18.5v-13L7.5 9.5zM16 9.7l4.6 4.6M20.6 9.7 16 14.3',
  photos: 'M6 4.5h12a2.5 2.5 0 0 1 2.5 2.5v10a2.5 2.5 0 0 1-2.5 2.5H6A2.5 2.5 0 0 1 3.5 17V7A2.5 2.5 0 0 1 6 4.5zM4 16.5l4.7-4.7 4.2 4.2 2.6-2.6 4.7 4.4M15.5 8.7h.01',
};

export const Icon = ({ name }: { name: keyof typeof ICONS }) => (
  <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
    <path d={ICONS[name]} />
  </svg>
);

const STAR = 'M0-12C1.5-3.5 3.5-1.5 12 0 3.5 1.5 1.5 3.5 0 12-1.5 3.5-3.5 1.5-12 0-3.5-1.5-1.5-3.5 0-12z';

export const Burst = () => (
  <svg class="over" viewBox="0 0 390 844" aria-hidden="true">
    {Array.from({ length: 9 }, (_, i) => (
      <g transform={`translate(${Math.round(186 + 118 * Math.cos(i * 0.7))} ${Math.round(420 + 108 * Math.sin(i * 0.7))}) scale(1.4)`}>
        <path class="burst" style={{ animationDelay: `${0.65 + i * 0.05}s` }} d={STAR} />
      </g>
    ))}
  </svg>
);

export const PearlRain = () => (
  <div class="rain" aria-hidden="true">
    {Array.from({ length: 16 }, (_, i) => (
      <img
        src={art[i % 3 ? `ball${i % 6}` : 'ball6']}
        alt=""
        style={{
          left: `${((i * 17 + 3) % 95)}%`,
          width: i % 3 ? '24px' : '36px',
          animationDelay: `${-((i * 0.61) % 5)}s`,
          animationDuration: `${3.6 + (i % 4) * 0.7}s`,
        }}
      />
    ))}
  </div>
);
