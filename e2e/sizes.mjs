// Opens every screen at many window sizes and checks nothing overlaps, spills out or leaves gaps.
import { createRequire } from 'node:module';
import { mkdirSync } from 'node:fs';
import { preview } from 'vite';
let pw;
try {
  pw = createRequire(import.meta.url)('playwright');
} catch {
  pw = createRequire('/opt/node22/lib/node_modules/')('playwright');
}
mkdirSync('e2e/shots', { recursive: true });
// Pass part of a size, such as 667, to check only that one.
const SIZES = [[320, 568], [360, 640], [375, 667], [390, 844], [430, 932], [600, 960], [768, 1024], [667, 375], [844, 390], [1024, 768], [1280, 640], [1440, 900], [1920, 950]].filter(([w, h]) => !process.argv[2] || `${w}x${h}`.includes(process.argv[2]));
const server = await preview({ preview: { port: 4181 }, logLevel: 'error' });
// Its own address, so two of these can run side by side.
const url = server.resolvedUrls.local[0];
const browser = await pw.chromium.launch();
const all = ['slip', 'cast', 'knit', 'off', 'purl'];
const save = (count, done) => JSON.stringify({ v: 1, count, done: Object.fromEntries(all.map((k) => [k, done.includes(k)])), gathered: done.length > 0, sound: false, pace: 2 });
const full = { slip: 1, cast: 12, knit: 8, off: 12, purl: 8 };
const press = (page, name) => page.getByRole('button', { name }).first().click({ timeout: 4000 });
const things = async (p) => { for (const t of [/Chunky/, /Needles/, /Scissors/]) await press(p, t); };
const SCREENS = {
  home: [save({ slip: 0, cast: 1, knit: 0, off: 0, purl: 0 }, []), async () => {}],
  lessons: [save(full, all), async (p) => press(p, 'Slip knot')],
  gather: [save({ slip: 0, cast: 1, knit: 0, off: 0, purl: 0 }, []), async (p) => { await press(p, 'Let’s go'); await things(p); }],
  learn: [save({ slip: 0, cast: 1, knit: 0, off: 0, purl: 0 }, []), async (p) => { await press(p, 'Let’s go'); await things(p); await press(p, 'Show me how'); }],
  real: [save({ ...full, purl: 3 }, all.slice(0, 4)), async (p) => press(p, 'Keep going')],
  fresh: [save({ ...full, purl: 0 }, all.slice(0, 4)), async (p) => { await press(p, 'Let’s go'); await press(p, 'Skip, I know this'); }],
  check: [save({ ...full, off: 12, purl: 8 }, all.slice(0, 4)), async (p) => press(p, /go|going/)],
  yay: [save({ ...full, off: 12, purl: 8 }, all.slice(0, 4)), async (p) => { await press(p, /go|going/); await press(p, 'Mine’s like that'); }],
  makes: [save(full, all), async (p) => press(p, 'Things you made')],
};
const problems = [];
await Promise.all(
  SIZES.map(async ([width, height]) => {
    for (const [name, [saved, steps]] of Object.entries(SCREENS)) {
      const ctx = await browser.newContext({ viewport: { width, height }, serviceWorkers: 'block', reducedMotion: 'reduce' });
      const page = await ctx.newPage();
      await page.addInitScript((s) => localStorage.setItem('knit-with-pip', s), saved);
      const at = `${width}x${height} ${name}`;
      try {
        await page.goto(url);
        await steps(page);
        await page.waitForFunction(() => [...document.images].every((i) => i.complete && i.naturalWidth));
        await page.waitForTimeout(250);
        const found = await page.evaluate(() => {
          const out = [];
          // Lettering has clear space around it, so measure only the ink.
          const box = (e) => {
            const r = e.getBoundingClientRect();
            if (!e.matches('.title img')) return r;
            const c = Object.assign(document.createElement('canvas'), { width: e.naturalWidth, height: e.naturalHeight });
            const g = c.getContext('2d');
            g.drawImage(e, 0, 0);
            const d = g.getImageData(0, 0, c.width, c.height).data;
            const xs = [], ys = [];
            for (let i = 3; i < d.length; i += 4) if (d[i]) xs.push((i >> 2) % c.width), ys.push(((i >> 2) / c.width) | 0);
            const k = r.width / c.width;
            const [l, t, rr, b] = [Math.min(...xs), Math.min(...ys), Math.max(...xs) + 1, Math.max(...ys) + 1].map((v) => v * k);
            return { left: r.left + l, top: r.top + t, right: r.left + rr, bottom: r.top + b, width: rr - l };
          };
          const label = (e) => (e.getAttribute('aria-label') || e.innerText || e.className || 'Title').trim().replace(/\s+/g, ' ').slice(0, 24);
          const shown = (e) => box(e).width > 0 && getComputedStyle(e).opacity !== '0';
          const parts = [...document.querySelectorAll('.icon, .panel button:not(.choices button), .panel label, .choices button, .where, .choices small, .tip, .title h1 img, .title p, .turn, .lesson-name, .beads, .lessons > *')].filter(shown);
          for (const [i, a] of parts.entries()) {
            const r = box(a);
            if (r.left < -1 || r.right > innerWidth + 1 || r.top < -1 || r.bottom > innerHeight + 1) out.push(`${label(a)} is off the screen`);
            for (const b of parts.slice(i + 1)) {
              if (a.contains(b) || b.contains(a)) continue;
              const q = box(b);
              const x = Math.min(r.right, q.right) - Math.max(r.left, q.left);
              const y = Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top);
              if (x > 2 && y > 2) out.push(`${label(a)} overlaps ${label(b)}`);
            }
          }
          for (const e of document.querySelectorAll('.choices button, .small, .main')) if (e.scrollWidth > e.clientWidth + 1) out.push(`${label(e)} does not fit its button`);
          const strips = [...document.querySelectorAll('.strip')].map(box);
          if (strips.length && (Math.min(...strips.map((s) => s.left)) > 1 || Math.max(...strips.map((s) => s.right)) < innerWidth - 1 || Math.min(...strips.map((s) => s.top)) > 1 || Math.max(...strips.map((s) => s.bottom)) < innerHeight - 1)) out.push('the picture leaves a gap');
          return out;
        });
        problems.push(...found.map((f) => `${at}: ${f}`));
        await page.screenshot({ path: `e2e/shots/size-${width}x${height}-${name}.png` });
      } catch (e) {
        problems.push(`${at}: ${e.message.split('\n')[0]}`);
      }
      await ctx.close();
    }
  }),
);
console.log(problems.length ? problems.sort().join('\n') : 'Every screen fits every size.');
process.exitCode = problems.length ? 1 : 0;
await browser.close();
await server.close();
