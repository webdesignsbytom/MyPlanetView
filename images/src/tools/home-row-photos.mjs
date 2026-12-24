// The home page's row of four travel photos between the members' words and the questions (24 Dec
// 2026, the user's wish: "a row of 4 images just like this from the challenges page"): each of
// HOME_ROW_PHOTOS' photos (client/src/assets/home/<id>.jpg, the home page's own, credited in
// client/src/utils/home/destinations.js) at its own width, as an AVIF and a WebP, for
// client/src/utils/home/homeRow.js.
//
// From the repo root (reads no env file):
//   node images/src/tools/home-row-photos.mjs
// It writes client/src/assets/home/row/<id>-<width>.avif and .webp and prints each one's width; if a
// width changed, change its imports in homeRow.js.
import sharp from 'sharp';
import { mkdir } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const inDir = resolve(root, 'client/src/assets/home');
const outDir = resolve(inDir, 'row');
// Cuernos del Paine, Hawa Mahal, Uluru and the Mamanuca Islands, left to right
const IDS = ['152', '356', '036', '242'];

await mkdir(outDir, { recursive: true });
for (const id of IDS) {
  const file = resolve(inDir, `${id}.jpg`);
  const { width } = await sharp(file).metadata();
  await sharp(file).avif({ quality: 60, chromaSubsampling: '4:2:0' }).toFile(resolve(outDir, `${id}-${width}.avif`));
  await sharp(file).webp({ quality: 82 }).toFile(resolve(outDir, `${id}-${width}.webp`));
  console.log(`${id}: ${width} wide`);
}
