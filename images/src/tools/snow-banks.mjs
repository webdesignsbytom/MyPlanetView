// The Christmas map's snow banked along the coasts (3 Dec 2026, the user's wish: "fluffy
// snow"): a soft blue shade just inside every coast, fading inland. One picture the map draws
// over the land (client/src/components/map/christmas/SnowBanks.jsx), so panning costs one
// bitmap a frame; it was an SVG blur filter on the land, which drew the whole map again
// offscreen whenever the map settled or the pointer moved onto another country (3 Dec 2026, the
// user's report: "a bit of lag when scrolling around the screen and a bit glitchy").
//
// From the repo root (reads only the client's outlines and projection):
//   node images/src/tools/snow-banks.mjs [--preview <file.png>]
// It writes client/src/assets/map/snow-banks.webp: the whole map from the North Pole line to
// the South Pole line (x 0–2000, y MAP_TOP–MAP_BOTTOM in map units), SCALE pixels a unit, as
// sea-depths.mjs's picture is. The land's outline is the countries' together, so only the
// coasts get a bank, never a border between two countries. --preview also writes it over the
// Christmas map's sea and snow.
import { mkdir } from 'node:fs/promises';
import { pathToFileURL, fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';
import sharp from 'sharp';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const shapesFile = resolve(root, 'client/src/utils/map/countryShapes.js');
const projectionFile = resolve(root, 'client/src/utils/map/projection.js');
const output = resolve(root, 'client/src/assets/map/snow-banks.webp');

const args = process.argv.slice(2);
const previewAt = args.indexOf('--preview');
const preview = previewAt >= 0 ? resolve(args[previewAt + 1]) : null;

// Pixels per map unit, as the sea's depths: the bank is soft, so this is enough while it shows
// (SnowBanks fades it out as the map zooms in, where it would grow wide)
const SCALE = 1.25;
// How far inland the shade reaches (map units: about 7 pixels with the whole world in view, as
// the filter it replaced drew it), and how deep it is at the coast
const BANK_UNITS = 7;
const BANK_OPACITY = 0.55;
// The blue of the shade: index.css's Christmas map, its snow's own shadow
const SHADE = [42, 74, 122];
// For --preview only: the Christmas map's sea and snow (index.css)
const PREVIEW_SEA = '#0b1630';
const PREVIEW_SNOW = '#f8fbff';

const { COUNTRY_SHAPES } = await import(pathToFileURL(shapesFile).href);
const { MAP_WIDTH, MAP_TOP, MAP_BOTTOM } = await import(pathToFileURL(projectionFile).href);
const width = Math.round(MAP_WIDTH * SCALE);
const height = Math.round((MAP_BOTTOM - MAP_TOP) * SCALE);
const viewBox = `0 ${MAP_TOP} ${MAP_WIDTH} ${MAP_BOTTOM - MAP_TOP}`;

const land = Object.values(COUNTRY_SHAPES)
  .flat()
  .map((d) => `<path d="${d}"/>`)
  .join('');
// Every country in white, with a hair of stroke so neighbours' shared borders leave no
// anti-aliased seam (which the blur would turn into a faint bank along the border)
const landSvg = (fill) =>
  Buffer.from(
    `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="${viewBox}"><g fill="${fill}" stroke="${fill}" stroke-width="0.3" stroke-linejoin="round">${land}</g></svg>`,
  );

// The land: 0 over the sea, 255 on land
const mask = await sharp(landSvg('#ffffff')).ensureAlpha().extractChannel('alpha').raw().toBuffer();
const single = { raw: { width, height, channels: 1 } };
// The land blurred: near a coast it falls off towards the sea's 0 (one channel: sharp hands a
// blurred single channel back as three)
const soft = await sharp(mask, single).blur(BANK_UNITS * SCALE).extractChannel(0).raw().toBuffer();
if (mask.length !== width * height || soft.length !== width * height) throw new Error('Expected one channel a pixel');

// The shade inside the land where the blurred land is thinner than the land: the filter's
// flood OUT the blurred land, IN the land
const rgba = Buffer.alloc(width * height * 4);
for (let i = 0; i < width * height; i += 1) {
  const a = BANK_OPACITY * (1 - soft[i] / 255) * (mask[i] / 255);
  if (a <= 0.004) continue;
  rgba[i * 4] = SHADE[0];
  rgba[i * 4 + 1] = SHADE[1];
  rgba[i * 4 + 2] = SHADE[2];
  rgba[i * 4 + 3] = Math.round(a * 255);
}

await mkdir(dirname(output), { recursive: true });
const raw = { raw: { width, height, channels: 4 } };
const info = await sharp(rgba, raw).webp({ quality: 80, alphaQuality: 80, effort: 6 }).toFile(output);
console.log(`${output}: ${width}x${height}, ${(info.size / 1024).toFixed(0)} KB`);

if (preview) {
  const snow = await sharp(landSvg(PREVIEW_SNOW)).png().toBuffer();
  await sharp({ create: { width, height, channels: 4, background: PREVIEW_SEA } })
    .composite([{ input: snow }, { input: await sharp(rgba, raw).png().toBuffer() }])
    .png()
    .toFile(preview);
  console.log(`preview: ${preview}`);
}
