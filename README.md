# Knit with Pip

An app that teaches you to knit with real yarn. Pip is a snail with a very small shell, and it only grows when you tell the app you made something on your own needles.

**Open it: https://safasalam.github.io/knit-with-pip/**

On a phone, use your browser's "Add to Home Screen" to keep it like an app.

## Lessons

1. **Slip knot**: loop, tuck, pull, snug, slide
2. **Casting on**: 12 stitches with the thumb-loop method
3. **Knit stitch**: in, around, through, off, for 8 rows
4. **Casting off**: knit, lift, over, finish, until the needles are empty and Pip gets a crown
5. **Purl stitch**: in, around, back, off. Eight rows that take turns between knit and purl, for smooth fabric

Ribbing, stripes and making it wider show in the list as "coming later".

You need chunky yarn, 5 mm needles and scissors.

## Run it

Needs Node 22.

```bash
npm install
```

```bash
npm run dev
```

## Test it

```bash
npm test
```

```bash
npm run build && npm run e2e
```

The browser tests need [Playwright](https://playwright.dev) and its Chromium installed.

## Where things are kept

Progress and photos stay in the browser on your device. Nothing is uploaded, so clearing the browser's data removes them.

## Code map

- `src/lessons.ts`: every lesson's words, moves and goals
- `src/progress.ts`: counting, saving, and how big the shell is
- `src/app.tsx`: the screens
- `src/art/`: the finished pixel animations. `wide/` holds the same scenes for laptops, tablets and sideways phones; `src/fit.ts` decides which to use
- `art/`: Blender (`bpy`) scripts the animations came from. `pip.py` renders Pip, `yarn.py` the yarn and needles, `pack.py`, `pack_friend.py` and `pack_wide.py` pack frames into strips (set `WIDE=500` when rendering for the wide ones), `lettering.py` (with `parts.py`) draws the lettering and pearls. One art pixel is 3 CSS pixels.

Lettering is Bodoni Moda and Jersey 15, both under the SIL Open Font License.
