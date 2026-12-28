// Photographs our own adverts' pictures from the dev page /dev/house-cards (HouseCardLabPage, its
// scenes in client/src/components/dev/HouseCardScenes.jsx; 29 Dec 2026, the user: "just create a
// dev page and make them there so we can take a proper photo"), into
// client/src/assets/houseCards/<card>-480.webp and .avif. With `--adverts <folder>`, it also saves
// each whole advert as it shows, for each kind of viewer, as PNGs in that folder.
//
// Run the site in mock mode first (from client/: BROWSER=none npx vite --mode mock --port 5177
// --strictPort), then from the repo root:
//   node images/src/tools/house-card-pictures.mjs 5177 [--adverts "<folder>"]
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '..');
const { chromium } = createRequire(path.join(root, 'client', 'package.json'))('@playwright/test');
const out = path.join(root, 'client', 'src', 'assets', 'houseCards');

const args = process.argv.slice(2);
const port = args[0];
const advertsAt = args.indexOf('--adverts');
const advertsDir = advertsAt >= 0 ? args[advertsAt + 1] : null;
if (!port) throw new Error('Give the mock site’s port: node images/src/tools/house-card-pictures.mjs 5177');

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1600, height: 1200 }, deviceScaleFactor: 2, reducedMotion: 'reduce', colorScheme: 'light' });
await page.goto(`http://localhost:${port}/dev/house-cards`, { waitUntil: 'commit', timeout: 180_000 });
await page.locator('[data-house-scene]').first().waitFor({ timeout: 180_000 });
// The shop's products drawn wearing their photos, and every picture loaded
await page.locator('[data-house-scene] [data-shop-preview="drawn"]').nth(4).waitFor({ timeout: 60_000 });
await page.waitForFunction(() => [...document.querySelectorAll('[data-house-scene] img')].every((img) => img.complete && img.naturalWidth > 0), null, { timeout: 60_000 });
// No dev server tab in any picture
await page.addStyleTag({ content: 'aside[aria-label="Mock mode"],section[aria-label="Cookie choices"]{display:none!important}' });

const scenes = page.locator('[data-house-scene]');
for (let i = 0; i < (await scenes.count()); i++) {
  const scene = scenes.nth(i);
  const key = await scene.getAttribute('data-house-scene');
  await scene.scrollIntoViewIfNeeded();
  const shot = sharp(await scene.screenshot()).resize(480, 480);
  await shot.clone().webp({ quality: 82 }).toFile(path.join(out, `${key}-480.webp`));
  await shot.clone().avif({ quality: 52 }).toFile(path.join(out, `${key}-480.avif`));
  console.log('picture', key);
}

if (advertsDir) {
  // The adverts as they show, after the pictures above are in (the page reloads them)
  await page.reload({ waitUntil: 'commit' });
  await page.locator('[data-house-card]').first().waitFor({ timeout: 180_000 });
  await page.addStyleTag({ content: 'aside[aria-label="Mock mode"],section[aria-label="Cookie choices"]{display:none!important}' });
  for (const audience of ['owner', 'member', 'visitor']) {
    const dir = path.join(advertsDir, audience);
    fs.mkdirSync(dir, { recursive: true });
    const cards = page.locator(`[data-house-lab-audience="${audience}"] [data-house-card]`);
    for (let i = 0; i < (await cards.count()); i++) {
      const card = cards.nth(i);
      const key = await card.getAttribute('data-house-card');
      await card.scrollIntoViewIfNeeded();
      // Its picture loads once it's near the screen
      await card.locator('img').evaluate((img) => (img.complete && img.naturalWidth > 0) || new Promise((done) => img.addEventListener('load', done, { once: true })));
      await card.screenshot({ path: path.join(dir, `${key}.png`) });
    }
    console.log('adverts', audience, await cards.count());
  }
}

await browser.close();
