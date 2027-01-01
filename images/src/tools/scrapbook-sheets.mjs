// The scrapbook page's "Still to see" grid (15 Dec 2026, the user's wish: every landmark not seen
// yet, in grey, in a grid like a collector's poster): its little grey models, packed into a few
// sheets, so the grid fetches a handful of files instead of a picture per landmark (the 885
// models' smallest pictures were 9.4 MB in 885 requests; packed in grey, under 1 KB a model).
// Every visitor gets the same sheets: the page shows a tile only for each landmark not seen on
// the map, each one a window onto its landmark's spot on its sheet.
//
// From the repo root, after node images/src/tools/landmark-models.mjs (it reads that tool's
// pictures and list): node images/src/tools/scrapbook-sheets.mjs
// Reads no env file. It writes:
//   - client/src/assets/scrapbook/scrapbook-<n>.avif and .webp, TILES_PER_SHEET tiles each, in
//     the order of the landmarks' names (the grid's usual order, so its sheets load one after
//     another as it scrolls);
//   - client/src/utils/scrapbook/scrapbookSheets.js, the sheets and each landmark's spot on them.
// One model per landmark: the one the page shows as its picture (utils/map/celebrationModels.js
// modelForLandmark, the list's last for that landmark). The landmarks' names come from the
// server's seed (server/prisma/seed/data/landmarks.js, then landmarksUnesco.js), as the page sorts
// by the names the server gives. A landmark with no model
// yet has no spot: the page draws it an empty slot.
// Every model is drawn from its picture with no shadow (24 Dec 2026, the user's wish: "all the
// landmark models we use in the scrapbook have to come from this folder with no shadow",
// client/src/assets/map/landmarkModelsNoShadow/, which landmark-models.mjs fills), else its usual
// one till that's made. It also writes client/src/utils/scrapbook/noShadowModels.js, the models
// that have them, which the page's cards, pages and cover draw (utils/scrapbook/modelPictures.js):
// run it again as more are made.
import { mkdir, readdir, rm, writeFile } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import sharp from 'sharp';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const modelsList = resolve(root, 'client/src/utils/map/landmarkModels.js');
const seedLandmarks = resolve(root, 'server/prisma/seed/data/landmarks.js');
const seedUnesco = resolve(root, 'server/prisma/seed/data/landmarksUnesco.js');
const sheetsDir = resolve(root, 'client/src/assets/scrapbook');
const target = resolve(root, 'client/src/utils/scrapbook/scrapbookSheets.js');
const plainDir = resolve(root, 'client/src/assets/map/landmarkModelsNoShadow');
const plainTarget = resolve(root, 'client/src/utils/scrapbook/noShadowModels.js');

// Each tile's box, in the sheet's pixels: drawn at about three quarters of it on the page, so
// sharp enough on a phone's screen
const TILE = { width: 120, height: 96 };
const COLUMNS = 20;
const TILES_PER_SHEET = 200;
// The quality each format is saved at (grey models on nothing compress well)
const AVIF_QUALITY = 50;
const WEBP_QUALITY = 75;

const { LANDMARK_MODELS, LANDMARK_MODEL_HEIGHTS } = await import(pathToFileURL(modelsList).href);
const { LANDMARKS: SEED_LANDMARKS } = await import(pathToFileURL(seedLandmarks).href);
const { UNESCO_LANDMARKS } = await import(pathToFileURL(seedUnesco).href);
const LANDMARKS = [...SEED_LANDMARKS, ...UNESCO_LANDMARKS];

// The model the page shows for each landmark: the list's last, as modelForLandmark's Map keeps
const modelByLandmark = new Map(LANDMARK_MODELS.map((model) => [model.landmark, model]));
const byName = new Intl.Collator('en', { sensitivity: 'base' });
const landmarks = LANDMARKS.filter((landmark) => modelByLandmark.has(landmark.wikidataId)).sort(
  (a, b) => byName.compare(a.name, b.name) || a.wikidataId.localeCompare(b.wikidataId),
);

// The models with every height of their picture with no shadow made yet
const plainFiles = new Set(await readdir(plainDir).catch(() => []));
const plainName = (model, height) => `${model.id}-${height}.webp`;
const hasPlain = (model) => LANDMARK_MODEL_HEIGHTS.every((height) => plainFiles.has(plainName(model, height)));

// A model's small picture on disk, with no shadow if it has one (the list holds the usual one's
// address, a file URL when run here)
const pictureFile = (model) => (hasPlain(model) ? join(plainDir, plainName(model, 160)) : fileURLToPath(model.images[160]));

async function tileOf(model) {
  return sharp(pictureFile(model))
    .resize(TILE.width, TILE.height, { fit: 'contain', background: { r: 0, g: 0, b: 0, alpha: 0 } })
    .greyscale()
    .png()
    .toBuffer();
}

await mkdir(sheetsDir, { recursive: true });
// Sheets from an earlier run that this one doesn't write again
for (const file of await readdir(sheetsDir)) {
  if (/^scrapbook-\d+\.(avif|webp)$/.test(file)) await rm(join(sheetsDir, file));
}

const sheets = [];
const spots = [];
for (let start = 0, number = 1; start < landmarks.length; start += TILES_PER_SHEET, number += 1) {
  const group = landmarks.slice(start, start + TILES_PER_SHEET);
  const rows = Math.ceil(group.length / COLUMNS);
  const width = COLUMNS * TILE.width;
  const height = rows * TILE.height;
  const tiles = await Promise.all(
    group.map(async (landmark, i) => {
      const model = modelByLandmark.get(landmark.wikidataId);
      const column = i % COLUMNS;
      const row = Math.floor(i / COLUMNS);
      spots.push([landmark.wikidataId, model.id, sheets.length, column, row]);
      return { input: await tileOf(model), left: column * TILE.width, top: row * TILE.height };
    }),
  );
  const raw = await sharp({ create: { width, height, channels: 4, background: { r: 0, g: 0, b: 0, alpha: 0 } } })
    .composite(tiles)
    .png()
    .toBuffer();
  const name = `scrapbook-${number}`;
  await sharp(raw).avif({ quality: AVIF_QUALITY }).toFile(join(sheetsDir, `${name}.avif`));
  await sharp(raw).webp({ quality: WEBP_QUALITY, alphaQuality: 80 }).toFile(join(sheetsDir, `${name}.webp`));
  sheets.push({ name, width, height });
  console.log(`${name}: ${group.length} models`);
}

const sheetLine = ({ name, width, height }) =>
  `  { avif: new URL('../../assets/scrapbook/${name}.avif', import.meta.url).href, webp: new URL('../../assets/scrapbook/${name}.webp', import.meta.url).href, width: ${width}, height: ${height} },`;
const spotLine = ([wikidataId, modelId, sheet, column, row]) => `  ${JSON.stringify(wikidataId)}: [${JSON.stringify(modelId)}, ${sheet}, ${column}, ${row}],`;

const output = `// Generated by images/src/tools/scrapbook-sheets.mjs from the landmark models' pictures. Don't edit
// by hand: run the tool again (after images/src/tools/landmark-models.mjs).
//
// The scrapbook page's grey "Still to see" grid (components/scrapbook/ScrapbookGrid.jsx): every
// landmark with a model, its little grey model packed on a sheet in the order of the landmarks'
// names. A tile is a window onto its spot: \`SCRAPBOOK_SPOTS[wikidataId]\` is the model shown, the
// sheet (an index into SCRAPBOOK_SHEETS), and its column and row there, each SCRAPBOOK_TILE in size.
// The sheets are addresses (new URL), never imports, so none loads until the grid asks.

export const SCRAPBOOK_TILE = { width: ${TILE.width}, height: ${TILE.height} };

export const SCRAPBOOK_SHEETS = [
${sheets.map(sheetLine).join('\n')}
];

export const SCRAPBOOK_SPOTS = {
${spots.map(spotLine).join('\n')}
};
`;
await mkdir(dirname(target), { recursive: true });
await writeFile(target, output);
console.log(`${landmarks.length} landmarks with a model on ${sheets.length} sheets -> ${target}`);

// The models' pictures with no shadow, by model id, for the rest of the scrapbook page
const plainModels = LANDMARK_MODELS.filter(hasPlain);
const plainLine = (model) =>
  `  ${JSON.stringify(model.id)}: { ${LANDMARK_MODEL_HEIGHTS.map((height) => `${height}: new URL('../../assets/map/landmarkModelsNoShadow/${plainName(model, height)}', import.meta.url).href`).join(', ')} },`;
const plainOutput = `// Generated by images/src/tools/scrapbook-sheets.mjs from client/src/assets/map/landmarkModelsNoShadow/.
// Don't edit by hand: run the tool again (after images/src/tools/landmark-models.mjs).
//
// The landmark models' pictures with no shadow under them, by model id and height: the scrapbook
// page draws every model with these (24 Dec 2026, the user's wish), a model not listed with its
// usual pictures till its are made (utils/scrapbook/modelPictures.js). Addresses (new URL), never
// imports, so none loads until a page shows it.

export const NO_SHADOW_MODELS = {
${[...new Map(plainModels.map((model) => [model.id, model])).values()].map(plainLine).join('\n')}
};
`;
await writeFile(plainTarget, plainOutput);
console.log(`${plainModels.length} of ${LANDMARK_MODELS.length} models with no shadow -> ${plainTarget}`);
