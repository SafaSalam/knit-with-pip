// Opens the app once, cuts the internet, and checks it still opens and teaches.
import { createRequire } from 'node:module';
import assert from 'node:assert/strict';
import { preview } from 'vite';
let pw;
try {
  pw = createRequire(import.meta.url)('playwright');
} catch {
  pw = createRequire('/opt/node22/lib/node_modules/')('playwright');
}
const server = await preview({ preview: { port: 4180 }, logLevel: 'error' });
const browser = await pw.chromium.launch();
try {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const page = await ctx.newPage();
  await page.goto('http://localhost:4180/');
  await page.evaluate(() => navigator.serviceWorker.ready);
  await page.reload();
  await page.waitForFunction(() => navigator.serviceWorker.controller);
  await server.close();
  await ctx.setOffline(true);
  await page.reload();
  await page.getByRole('button', { name: 'Let’s go' }).click();
  await page.waitForTimeout(500);
  const broken = await page.evaluate(() => [...document.images].filter((i) => !i.naturalWidth).map((i) => i.src));
  assert.deepEqual(broken, []);
  assert.equal(await page.locator('h1 img').getAttribute('alt'), 'Find these for real');
  console.log('Works offline.');
} catch (e) {
  console.error(e.message);
  process.exitCode = 1;
} finally {
  await browser.close();
  process.exit();
}
