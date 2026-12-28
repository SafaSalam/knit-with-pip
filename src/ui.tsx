import type { ComponentChildren } from 'preact';
import { useEffect, useRef } from 'preact/hooks';
import { art } from './art';
import { WIDE_AT } from './fit';

/** A row of animation frames shown one at a time, in scene coordinates (390 by 844). */
export function Strip(p: { name: string; frames: number; at?: [number, number, number, number]; mode?: 'loop' | 'once'; hidden?: boolean; wide?: boolean }) {
  const [x, y, w, h] = p.at ?? (p.wide ? WIDE_AT : [0, 0, 390, 846]);
  return (
    <div class="strip" style={{ left: `${x}px`, top: `${y}px`, width: `${w}px`, height: `${h}px`, opacity: p.hidden ? 0 : 1 }}>
      <img src={art[p.wide ? `wide/${p.name}` : p.name]} alt="" class={`${p.mode ?? 'loop'}${p.frames}`} style={{ width: `${w * p.frames}px`, height: `${h}px` }} />
    </div>
  );
}

/** `colour` picks one of the six shell colours, repeating. Without it the pearl is cream. */
export const Pearl = ({ full, big, colour }: { full: boolean; big?: boolean; colour?: number }) => (
  <img
    class="pearl"
    src={art[big ? 'pearl' : !full ? 'ring' : colour === undefined ? 'bead' : `bead${colour % 6}`]}
    width={big ? 36 : 24}
    height={big ? 36 : 24}
    alt=""
  />
);

export function Beads({ n, of, label }: { n: number; of: number; label: string }) {
  return (
    <div class={`beads${of > 8 ? ' many' : ''}`} role="img" aria-label={label}>
      {Array.from({ length: of }, (_, i) => (
        <Pearl key={i} full={i < n} colour={i} />
      ))}
    </div>
  );
}

/** Pixel lettering is a picture, so the words go in its alt text. */
export function Title(p: { name: string; text: string; sub: string; word?: boolean }) {
  const ref = useRef<HTMLHeadingElement>(null);
  useEffect(() => ref.current?.focus({ preventScroll: true }), [p.word ? '' : p.name]);
  return (
    <header class="title">
      <h1 ref={ref} tabIndex={-1} aria-live={p.word ? 'polite' : undefined}>
        <img src={art[`t_${p.name}`]} alt={p.text} />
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
  back: 'M14 3h3v3h-3zM11 6h3v3h-3zM8 9h3v3H8zM11 12h3v3h-3zM14 15h3v3h-3z',
  up: 'M3 14h3v3H3zM6 11h3v3H6zM9 8h3v3H9zM12 11h3v3h-3zM15 14h3v3h-3z',
  sound: 'M3 9h4v6H3zM7 7h2v10H7zM9 5h2v14H9zM14 9h2v6h-2zM18 6h2v12h-2z',
  mute: 'M3 9h4v6H3zM7 7h2v10H7zM9 5h2v14H9zM14 8h2v2h-2zM16 10h2v4h-2zM18 8h2v2h-2zM14 14h2v2h-2zM18 14h2v2h-2z',
  photos: 'M3 5h18v2H3zM3 7h2v12H3zM19 7h2v12h-2zM5 17h14v2H5zM7 13h2v4H7zM9 11h2v6H9zM11 13h2v4h-2zM13 11h2v6h-2zM15 13h2v4h-2zM14 8h2v2h-2z',
};

export const Icon = ({ name }: { name: keyof typeof ICONS }) => (
  <svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor" shape-rendering="crispEdges" aria-hidden="true">
    <path d={ICONS[name]} />
  </svg>
);

const STAR = 'M-1-10h2v6h3v3h6v2H4v3H1v6h-2V4h-3V1h-6v-2h6v-3h3z';

export const Sparkles = () => (
  <svg class="over" viewBox="0 0 390 844" aria-hidden="true">
    {[[104, 418, 0], [180, 250, -2.2], [46, 280, -0.7], [330, 230, -1.5]].map(([x, y, d]) => (
      <g transform={`translate(${x} ${y})`}>
        <path class="twinkle" style={{ animationDelay: `${d}s` }} d={STAR} />
      </g>
    ))}
  </svg>
);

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
        src={art[i % 3 ? `bead${i % 6}` : 'pearl']}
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
