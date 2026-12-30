# Knit with Pip

[![Open the app](https://img.shields.io/badge/Open%20the%20app-2EA44F)](https://safasalam.github.io/knit-with-pip/)
![Preact](https://img.shields.io/badge/Preact-673AB8?logo=preact&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?logo=typescript&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-646CFF?logo=vite&logoColor=white)
![PWA](https://img.shields.io/badge/PWA-5A0FC8?logo=pwa&logoColor=white)

An app that teaches you to knit with real yarn. Pip is a snail with a very small shell, and it only grows when you tell the app you made something on your own needles.

**Open it: https://safasalam.github.io/knit-with-pip/**

| Pip at home | The first step of a slip knot |
| --- | --- |
| ![Pip at home](docs/screenshots/home.jpg) | ![The first step of a slip knot](docs/screenshots/slip-knot.jpg) |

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
- `src/art/`: the finished pictures. Pip is made of pieces that the stylesheet moves; each lesson move is a sheet of 12 frames painted on a canvas, and `sheets.json` says where each one goes. `wide/` holds the same scenes for laptops, tablets and sideways phones; `src/fit.ts` decides which to use
- `art/`: Blender (`bpy`) scripts the pictures came from. `pip.py` renders Pip and the room, `yarn.py` (with `scene.py`) the yarn and needles, and `pack.py` turns those into `src/art/`

Lettering is Bodoni Moda and Quicksand, both under the SIL Open Font License.
