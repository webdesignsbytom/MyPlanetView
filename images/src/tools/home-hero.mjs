// The home page hero's picture (29 Nov 2026, the user's choice: the draft's background picture
// 19, "Travel collage with tram, mountains, and cove"): one picture, at its own width (at most
// 1920), as an AVIF (4:2:0, which keeps it smaller than the WebP) and a WebP. The hero draws it
// much wider than a phone's screen (it covers the stacked introduction and globe), so every
// screen takes the one size.
//
// From the repo root (reads no env file):
//   node images/src/tools/home-hero.mjs "<picture>"
// It replaces client/src/assets/home/hero-<width>.avif and .webp; a WebP no wider than the most
// is copied as it is, so it's never encoded twice. If its size changed, change the imports,
// HERO_WIDTH and HERO_HEIGHT in client/src/components/home/HomeHeroPicture.jsx.
import { copyFile, mkdir, readdir, rm, stat } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';
import sharp from 'sharp';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const outDir = resolve(root, 'client/src/assets/home');
const MAX_WIDTH = 1920;

async function main() {
  const file = process.argv[2];
  if (!file) throw new Error('Give the picture: node images/src/tools/home-hero.mjs "<picture>"');
  const source = sharp(file);
  const { width, format } = await source.metadata();
  const size = Math.min(width, MAX_WIDTH);

  await mkdir(outDir, { recursive: true });
  for (const old of await readdir(outDir)) {
    if (/^hero-\d+\.(avif|webp)$/.test(old)) await rm(resolve(outDir, old));
  }
  const name = (ext) => resolve(outDir, `hero-${size}.${ext}`);
  const resized = source.clone().resize({ width: size, withoutEnlargement: true });
  await resized.clone().avif({ quality: 55, effort: 6, chromaSubsampling: '4:2:0' }).toFile(name('avif'));
  if (format === 'webp' && width <= MAX_WIDTH) await copyFile(file, name('webp'));
  else await resized.clone().webp({ quality: 80, effort: 6 }).toFile(name('webp'));

  for (const ext of ['avif', 'webp']) {
    console.log(`hero-${size}.${ext} (${Math.round((await stat(name(ext))).size / 1024)} KB)`);
  }
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
