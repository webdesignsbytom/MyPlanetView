// The FAQ page's pictures of the site (3 Dec 2026, the user's wish: pictures of the map before
// the questions; then "landscape images ... images that fit the container. 3 images max"; then
// "even more landscape", the passport open on both pages with the page round it; since 17 Dec
// 2026, the user's wish, "3 images ... photos of the website", the three prints in its top; a
// fourth on 19 Dec 2026, the user's wish: "4 photos with another one taken from the map page of
// anything for now"): four screenshots, each 2:1, the thing itself, never a page shrunk. Three
// are of mock mode (`npm run dev:mock`, the demo couple's map), every menu on the map put away
// with the toolbar's "Hide the menus" tab, and the tab, the "Mock mode" badge
// and the map's notes are hidden; the pointer rests on the sea, so no country wears the hover
// colour. Shot at 1280 × 640, twice the pixels:
//   plan.png         Settings open at Plan, the First Class stamp and the free month (25 Dec
//                    2026, the user's choice, in place of Europe on the world map): the showcase
//                    account's shot (Page Images, map-settings-plan-1440x900.png) cut to the panel,
//                    2500 × 1250 from 190, 275
//   passport.png     the whole book open at France with the page's navy round it (a 2:1 frame
//                    centred on the book, the page bar hidden)
//   country-map.png  the United States on its own map, one step in, with its landmark models
//   whole-world.png  the map page as it opens at 1280 × 640, the whole world, the demo couple's
//                    stars and strings on every continent
// Each is written as an AVIF and a WebP at 480 and 960 wide (the prints are about 32rem at most
// on a wide screen, most of the screen's width on a phone).
//
// From the repo root (reads no env file):
//   node images/src/tools/faq-pictures.mjs "<folder of the four PNGs>"
//   node images/src/tools/faq-pictures.mjs "<folder>" --only whole-world,passport
// It replaces client/src/assets/faq/<name>-<width>.* of the pictures it makes (never the closing
// banner's photo, which lives there too). If a name or size changes, change the imports in
// client/src/utils/faq/faqPictures.js.
import { mkdir, readdir, rm, stat } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';
import sharp from 'sharp';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const outDir = resolve(root, 'client/src/assets/faq');
const NAMES = ['country-map', 'passport', 'plan', 'whole-world'];
const WIDTHS = [480, 960];
const RATIO = 1 / 2;

async function writePicture(folder, name) {
  const file = resolve(folder, `${name}.png`);
  if (!existsSync(file)) throw new Error(`Missing ${file}`);
  for (const width of WIDTHS) {
    // Cover a 2:1 box from the middle, so a screenshot a few pixels off still fits
    const picture = sharp(file).resize({ width, height: Math.round(width * RATIO), fit: 'cover', position: 'centre' });
    const out = (ext) => resolve(outDir, `${name}-${width}.${ext}`);
    await picture.clone().avif({ quality: 55, effort: 6, chromaSubsampling: '4:2:0' }).toFile(out('avif'));
    await picture.clone().webp({ quality: 80, effort: 6 }).toFile(out('webp'));
    const sizes = await Promise.all(['avif', 'webp'].map(async (ext) => `${ext} ${Math.round((await stat(out(ext))).size / 1024)} KB`));
    console.log(`${name}-${width}: ${sizes.join(', ')}`);
  }
}

async function main() {
  const args = process.argv.slice(2);
  const at = args.indexOf('--only');
  const only = at === -1 ? null : (args[at + 1] || '').split(',').filter(Boolean);
  const folder = args.find((arg, index) => !arg.startsWith('--') && index !== at + 1);
  if (!folder) throw new Error('Give the folder: node images/src/tools/faq-pictures.mjs "<folder of the four PNGs>" [--only name,name]');
  const unknown = (only || []).filter((name) => !NAMES.includes(name));
  if (unknown.length) throw new Error(`Not one of the pictures: ${unknown.join(', ')} (${NAMES.join(', ')})`);
  const names = only || NAMES;
  await mkdir(outDir, { recursive: true });
  // Only these pictures' old files: the banner's photo is in the same folder
  for (const old of await readdir(outDir)) {
    if (names.some((name) => new RegExp(`^${name}-\\d+\\.(avif|webp)$`).test(old))) await rm(resolve(outDir, old));
  }
  for (const name of names) await writePicture(folder, name);
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
