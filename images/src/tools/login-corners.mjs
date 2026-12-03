// The login page's torn photo corners (3 Dec 2026, the user's design: a piece of a photo torn
// out with its white paper edge, a Lisbon tram at the bottom left and the mountains at the top
// right). Each piece is a picture with a transparent ground around its tear; the first ones
// were cut out of the user's own mock-up of the page, until they have the pictures they want.
// Each is written at its own width (at most 1000) as an AVIF and a WebP, both keeping the
// transparency, its transparent margins trimmed.
//
// From the repo root (reads no env file):
//   node images/src/tools/login-corners.mjs "<bottom-left piece>" "<top-right piece>"
// It replaces client/src/assets/login/tear-left-<width>.* and tear-right-<width>.*. If a size
// changed, change the imports and sizes in client/src/components/site/TornCorners.jsx.
import { mkdir, readdir, rm, stat } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';
import sharp from 'sharp';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const outDir = resolve(root, 'client/src/assets/login');
const MAX_WIDTH = 1000;

async function writePiece(file, side) {
  const trimmed = await sharp(file).ensureAlpha().trim({ threshold: 0 }).png().toBuffer();
  const { width, height } = await sharp(trimmed).metadata();
  const size = Math.min(width, MAX_WIDTH);
  const piece = sharp(trimmed).resize({ width: size, withoutEnlargement: true });
  const name = (ext) => resolve(outDir, `tear-${side}-${size}.${ext}`);
  await piece.clone().avif({ quality: 60, effort: 6, chromaSubsampling: '4:2:0' }).toFile(name('avif'));
  await piece.clone().webp({ quality: 82, alphaQuality: 90, effort: 6 }).toFile(name('webp'));
  for (const ext of ['avif', 'webp']) {
    const kb = Math.round((await stat(name(ext))).size / 1024);
    console.log(`tear-${side}-${size}.${ext} ${size} × ${Math.round((height * size) / width)} (${kb} KB)`);
  }
}

async function main() {
  const [left, right] = process.argv.slice(2);
  if (!left || !right) {
    throw new Error('Give both pieces: node images/src/tools/login-corners.mjs "<bottom-left>" "<top-right>"');
  }
  await mkdir(outDir, { recursive: true });
  for (const old of await readdir(outDir)) {
    if (/^tear-(left|right)-\d+\.(avif|webp)$/.test(old)) await rm(resolve(outDir, old));
  }
  await writePiece(left, 'left');
  await writePiece(right, 'right');
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
