// Walks through all five lessons in a real browser, the way a learner would.
import { createRequire } from 'node:module';
import { mkdirSync, readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { preview } from 'vite';
const require = createRequire(import.meta.url);
let pw;
try {
  pw = require('playwright');
} catch {
  pw = createRequire('/opt/node22/lib/node_modules/')('playwright');
}

mkdirSync('e2e/shots', { recursive: true });
const server = await preview({ preview: { port: 4179 }, logLevel: 'error' });
const url = 'http://localhost:4179/';
const browser = await pw.chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
const problems = [];
const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: 'block' });
ctx.setDefaultTimeout(6000);
const page = await ctx.newPage();
page.on('pageerror', (e) => problems.push(e.message));
page.on('console', (m) => m.type() === 'error' && problems.push(m.text()));
page.on('response', (r) => r.status() >= 400 && problems.push(`${r.status()} ${r.url()}`));

const press = (name, exact = false) => page.getByRole('button', { name, exact }).click();
const title = () => page.locator('h1').innerText();
const shot = (n) => page.screenshot({ path: `e2e/shots/${n}.png` });
const shell = () => page.locator('.scene img[src*="shell"]').getAttribute('src').then((s) => +s.match(/shell(\d+)/)[1]);

try {
  // One picture fails the first few times, as a busy server might
  const flaky = await ctx.newPage();
  let fails = 0;
  await flaky.route(/room-/, (r) => (fails++ < 2 ? r.fulfill({ status: 503 }) : r.continue()));
  await flaky.goto(url);
  await flaky.waitForFunction(() => document.querySelector('.room')?.naturalWidth > 0);
  await flaky.close();

  await page.goto(url);
  await page.waitForTimeout(800);
  await shot('home');
  assert.equal(await shell(), 0);
  await press('Boop Pip');
  assert.equal(await page.getByRole('status').innerText(), 'Boop received!');
  await press('Slip knot');
  await shot('lessons');
  await press('Knit stitch', true);
  assert.equal(await page.getByRole('status').innerText(), 'One lesson at a time');
  await press('Slip knot', false).catch(() => page.locator('.lesson-name').click());

  await press('Let’s go');
  assert.equal(await title(), 'Find these for real');
  await press('Still looking');
  assert.equal(await title(), 'Find these for real');
  for (const t of ['Chunky yarn', 'Scissors', 'Needles']) await press(new RegExp(t));
  await shot('gather');
  await press('Show me how');

  // Slip knot: practise three times, then make a real one
  for (let r = 0; r < 3; r++) for (const m of ['Loop', 'Tuck', 'Pull', 'Snug', 'Slide']) await press(m, true);
  await page.waitForTimeout(950);
  await shot('slip');
  await press('Now for real');
  await press('I tied one');
  await page.waitForTimeout(1700);
  assert.equal(await shell(), 1);
  await shot('grow');
  await press('Check mine');
  await press('It’s stuck');
  await page.waitForTimeout(950);
  await shot('check-slip');
  await press('Fixed it');
  assert.equal(await title(), 'You tied a slip knot');

  // Keep a photo
  const png = readFileSync('public/icon-512.png');
  await page.locator('input[type=file]').setInputFiles({ name: 'knot.png', mimeType: 'image/png', buffer: png });
  await page.getByText('Saved! Add another?').waitFor();
  await shot('yay');

  // Casting on: the slip knot is stitch one, eleven more to make
  await press('Next: casting on');
  await page.waitForTimeout(950);
  await shot('cast');
  await press('Skip, I know this');
  await press('Options');
  await press('Pause', true);
  for (let i = 2; i <= 5; i++) await press('I made one');
  await press(/Take one stitch/);
  await press('I made one');
  await press('I made one');
  assert.equal(await title(), 'Pip grew a little');

  // Closing the app halfway keeps the count
  await page.reload();
  await page.waitForTimeout(400);
  assert.equal(await page.getByText('6 of 12 stitches').count(), 1);
  assert.equal(await shell(), 2);
  await press('Keep going');
  for (let i = 7; i <= 12; i++) await press('I made one');
  await press('Check mine');
  await page.waitForTimeout(950);
  await shot('check-cast');
  await press('Mine’s like that');
  await press('Next: knit stitch');

  // Knit stitch: the beat moves on by itself, and every row grows Pip
  await press('Skip, I know this');
  assert.equal(await title(), 'In');
  await page.waitForTimeout(2200);
  assert.equal(await title(), 'Around');
  await shot('knit');
  for (let r = 1; r <= 8; r++) {
    await press('I finished a row');
    await page.waitForTimeout(760);
    if (r < 8) {
      assert.equal(await shell(), Math.min(10, 3 + r));
      await press(`On to row ${r + 1}`);
    }
  }
  await press('Check mine');
  await press('It has a hole');
  await shot('check-knit');
  await press('It got wider');
  await press('Fixed it');
  assert.equal(await title(), 'You really knitted that');
  await page.waitForTimeout(700);
  await shot('done');

  // Casting off: the beat skips the closing move until one stitch is left
  await press('Next: casting off');
  for (let r = 0; r < 3; r++) for (const m of ['Knit', 'Lift', 'Over', 'Finish']) await press(m, true);
  await page.waitForTimeout(950);
  await shot('off-finish');
  await press('Lift', true);
  await page.waitForTimeout(950);
  await shot('off-lift');
  await press('Now for real');
  const seen = new Set();
  for (let i = 0; i < 18; i++) {
    seen.add(await title());
    await page.waitForTimeout(400);
  }
  assert.deepEqual([...seen].sort(), ['Knit', 'Lift', 'Over']);
  for (let i = 1; i <= 11; i++) await press('One’s off');
  assert.equal(await title(), 'Finish');
  await page.waitForTimeout(2300);
  assert.equal(await title(), 'Finish');
  await shot('off-last');
  await page.reload();
  await press('Keep going');
  assert.equal(await title(), 'Finish');
  await press('All done');
  assert.equal(await title(), 'Pip got a crown');
  await page.waitForTimeout(800);
  assert.equal(await page.locator('.scene img[src*="crown-"]').count(), 1);
  await shot('crown');
  await press('Check mine');
  await page.waitForTimeout(300);
  await shot('check-off');
  await press('Puckered');
  await shot('check-off2');
  await press('Fixed it');
  assert.equal(await title(), 'You made a real thing');
  await page.waitForTimeout(500);
  await shot('done-off');

  // Purling: needs a new needleful, then knit and purl rows take turns
  await press('Next: purl stitch');
  for (let r = 0; r < 3; r++) for (const m of ['In', 'Around', 'Back', 'Off']) await press(m, true);
  await press('Around', true);
  await page.waitForTimeout(950);
  await shot('purl-around');
  await press('Now for real');
  assert.equal(await title(), 'Fill your needle');
  await page.waitForTimeout(950);
  await shot('purl-fresh');
  await press('Remind me how');
  assert.equal(await title(), 'Twist');
  await press('Skip, I know this');
  // Pip already grew for these, so a repeat goes straight to the check
  for (let i = 2; i <= 12; i++) await press('I made one');
  await press('Mine’s like that');
  await press('Next: purl stitch');
  await press('Skip, I know this');
  await press('They’re on');
  for (let r = 1; r <= 8; r++) {
    const kind = r % 2 ? 'knit' : 'purl';
    await page.getByText(`Row ${r}: ${kind} this one`).waitFor();
    assert.equal(await page.getByRole('button', { name: r % 2 ? 'Through' : 'Back', exact: true }).count(), 1);
    if (r === 2) {
      await page.waitForTimeout(950);
      await shot('purl-row');
    }
    if (r === 4) {
      await page.reload();
      await press('Keep going');
      await page.getByText('Row 4: purl this one').waitFor();
    }
    await press('I finished a row');
  }
  assert.equal(await title(), 'Pip made a friend');
  await page.waitForTimeout(900);
  assert.equal(await page.locator('.scene img[src*="friend-"]').count(), 1);
  await shot('friend');
  await press('Check mine');
  assert.ok(await page.locator('canvas').getAttribute('data-ready'), 'a downloaded picture shows straight away');
  await shot('check-purl');
  await press('Bumpy line');
  await page.waitForTimeout(200);
  await shot('check-purl2');
  await press('Fixed it');
  assert.equal(await title(), 'Smooth as satin');

  // That piece is cast off too, then a new one begins
  await press('Next: casting off');
  await press('Skip, I know this');
  for (let i = 1; i <= 11; i++) await press('One’s off');
  await press('All done');
  await press('Mine’s like that');
  await page.locator('.panel .main').last().click();
  assert.equal(await page.locator('.lesson-name').innerText(), 'Slip knot');

  // The phone's back button returns home
  await press('Things you made');
  await page.locator('figure img').waitFor();
  assert.equal(await page.locator('figure').count(), 1);
  await shot('makes');
  await press(/Delete photo/);
  await press('Delete it');
  await page.getByText('Nothing here yet').waitFor();
  await page.goBack();
  assert.equal(await title(), 'Knit Pip a bigger shell');

  // Other screens
  for (const [n, w, h] of [['small', 375, 600], ['tall', 412, 915], ['desktop', 1280, 800]]) {
    await page.setViewportSize({ width: w, height: h });
    await page.waitForTimeout(250);
    await shot(`home-${n}`);
    const over = await page.evaluate(() => [...document.querySelectorAll('.panel, .panel button, .title')].filter((e) => { const r = e.getBoundingClientRect(); return r.left < -1 || r.right > innerWidth + 1 || r.bottom > innerHeight + 1 || e.scrollWidth > e.clientWidth + 1; }).map((e) => e.className));
    assert.deepEqual(over, [], `${n}: something is cut off`);
  }
  await page.setViewportSize({ width: 375, height: 600 });
  await press('Do it again');
  await page.waitForTimeout(950);
  await shot('learn-small');
  assert.deepEqual(problems, []);
  console.log('All five lessons work.');
} catch (e) {
  await shot('failed');
  console.error(e.message, problems);
  process.exitCode = 1;
} finally {
  await browser.close();
  await server.close();
}
