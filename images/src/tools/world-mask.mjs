// The world's land as one small picture (19 Dec 2026, the user's design for the map switcher:
// each map a ticket with a gold world map on its left). The map switcher draws it as a mask in
// the look's gold (components/map/WorldMapIcon.jsx), so the colour stays a token and follows
// Black and white; one small picture, as drawing every country's outline on every ticket would
// be some 58,000 points a ticket.
//
// From the repo root (reads only the client's outlines):
//   node images/src/tools/world-mask.mjs [--preview <file.png>]
// It writes client/src/assets/map/world-land.webp: every country but Antarctica in white on
// nothing, cropped to the land, WIDTH pixels wide (three times the 80 pixels it's drawn at most,
// for a phone's screen). The pieces too small to show at that size are left out, so no grey
// specks of islands; the rest are one path, with a hair of stroke to thicken the coasts.
// Print the size it gives, and keep WorldMapIcon's aspect ratio the same.
import { mkdir } from 'node:fs/promises';
import { pathToFileURL, fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';
import sharp from 'sharp';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const shapesFile = resolve(root, 'client/src/utils/map/countryShapes.js');
const output = resolve(root, 'client/src/assets/map/world-land.webp');

const args = process.argv.slice(2);
const previewAt = args.indexOf('--preview');
const preview = previewAt >= 0 ? resolve(args[previewAt + 1]) : null;

// The picture's width in pixels, and the land drawn first at one pixel a map unit (2000 wide)
const WIDTH = 240;
// A piece of land under this many map units across is left out (about a pixel and a half at WIDTH)
const SMALLEST = 12;
// The stroke round every piece, in map units: closes the seams and thickens the coast a little,
// so the continents read at 64 pixels across
const STROKE = 2.5;

const { COUNTRY_SHAPES } = await import(pathToFileURL(shapesFile).href);

// 'M 1 2 3 4 … Z' (the outlines' pieces: a move, then points) -> [[1, 2], [3, 4], …]
const pointsOf = (d) => {
  const numbers = d.replace(/[MLZ]/g, ' ').trim().split(/\s+/).map(Number);
  const points = [];
  for (let i = 0; i + 1 < numbers.length; i += 2) points.push([numbers[i], numbers[i + 1]]);
  return points;
};

const box = { left: Infinity, top: Infinity, right: -Infinity, bottom: -Infinity };
const pieces = [];
for (const [code, paths] of Object.entries(COUNTRY_SHAPES)) {
  if (code === 'AQ') continue;
  for (const path of paths) {
    // A path may hold a ring and its holes (an enclave): its first ring decides its size
    const rings = path.split(/(?=M)/);
    const outer = pointsOf(rings[0]);
    const xs = outer.map((p) => p[0]);
    const ys = outer.map((p) => p[1]);
    const left = Math.min(...xs);
    const right = Math.max(...xs);
    const top = Math.min(...ys);
    const bottom = Math.max(...ys);
    if (Math.max(right - left, bottom - top) < SMALLEST) continue;
    pieces.push(path);
    box.left = Math.min(box.left, left);
    box.right = Math.max(box.right, right);
    box.top = Math.min(box.top, top);
    box.bottom = Math.max(box.bottom, bottom);
  }
}

const pad = STROKE;
const viewBox = [box.left - pad, box.top - pad, box.right - box.left + pad * 2, box.bottom - box.top + pad * 2];
const bigWidth = Math.round(viewBox[2]);
const bigHeight = Math.round(viewBox[3]);
const height = Math.round((WIDTH * viewBox[3]) / viewBox[2]);
// All the land as one path: drawn country by country, each one's edge was smoothed on its own and
// a faint line showed along every border; one path is smoothed as a whole
const land = `<path d="${pieces.join(' ')}"/>`;
const svg = (fill) =>
  Buffer.from(
    `<svg xmlns="http://www.w3.org/2000/svg" width="${bigWidth}" height="${bigHeight}" viewBox="${viewBox.join(' ')}"><g fill="${fill}" stroke="${fill}" stroke-width="${STROKE}" stroke-linejoin="round">${land}</g></svg>`,
  );

await mkdir(dirname(output), { recursive: true });
// Mitchell, not Lanczos: Lanczos rings, leaving a pale halo along every coast
const info = await sharp(svg('#ffffff'))
  .resize({ width: WIDTH, height, kernel: 'mitchell' })
  .webp({ lossless: true, effort: 6 })
  .toFile(output);
console.log(`${output}: ${info.width}x${info.height} (aspect ${info.width}/${info.height}), ${(info.size / 1024).toFixed(1)} KB, ${pieces.length} pieces`);

if (preview) {
  // The mask in gold on the switcher's navy
  const gold = await sharp(svg('#edbd64')).resize({ width: WIDTH, height, kernel: 'mitchell' }).png().toBuffer();
  await sharp({ create: { width: WIDTH, height, channels: 4, background: '#05233f' } })
    .composite([{ input: gold }])
    .png()
    .toFile(preview);
  console.log(`preview: ${preview}`);
}
