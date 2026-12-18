// The landmark icons of a country map's list (18 Dec 2026, the user's design and pictures): one
// PNG per kind of place, named as the kind is ("ancient-ruins.png", "mosque.png", "waterfall.png";
// the kinds are LANDMARK_KINDS in client/src/utils/map/landmarkIconKinds.js), drawn in any colour
// on a transparent ground.
//
// From the repo root, after the folder changes:
//   node images/src/tools/landmark-icons.mjs "<folder of the PNGs>"
// It reads no env file. Each picture is cut to what's drawn, put in the middle of a square 128 px
// across and kept as its shape alone (white where drawn, see-through elsewhere, the faint haze
// some carry under their see-through parts dropped, and dark detail drawn on the shape
// see-through, DARK), so the site colours it with a mask in the
// look's own gold (LandmarkKindIcon). It writes client/src/assets/map/landmarkIcons/<kind>.webp
// and the generated client/src/utils/map/landmarkIconFiles.js, and deletes the icons of kinds no
// longer in the folder. A kind with no picture keeps the stand-in.
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const KINDS_FILE = path.join(ROOT, 'client/src/utils/map/landmarkIconKinds.js');
const OUT = path.join(ROOT, 'client/src/assets/map/landmarkIcons');
const LIST_FILE = path.join(ROOT, 'client/src/utils/map/landmarkIconFiles.js');
const SIZE = 128;
// See-through levels: at or under FAINT gone, from SOLID up wholly drawn, between them smooth
// edges. What's drawn is the box of the pixels at least half drawn
const FAINT = 40;
const SOLID = 200;
const DRAWN = 128;
// Dark parts are see-through too (18 Dec 2026, the second lot): a few pictures draw their detail
// in dark brown on the gold (the factory's windows and gear, the cave's mouth, the opera house's
// lines, the desert's shading), which a one-colour mask would fill in. Lightness at or under
// DARK gone, from LIGHT up wholly drawn, between them smooth. The gold is about 0.68.
const DARK = 0.4;
const LIGHT = 0.55;
const lightness = (r, g, b) => (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255;

const folder = process.argv[2];
if (!folder) {
  console.error('Usage: node images/src/tools/landmark-icons.mjs "<folder of the PNGs>"');
  process.exit(1);
}

// The kinds, read from the client's list: the keys of LANDMARK_KINDS
const source = await fs.readFile(KINDS_FILE, 'utf8');
const block = source.match(/LANDMARK_KINDS = Object\.freeze\(\{([\s\S]*?)\n\}\);/)?.[1] ?? '';
const kinds = new Set([...block.matchAll(/^\s+'?([a-z-]+)'?:/gm)].map(([, kind]) => kind));
if (!kinds.size) throw new Error(`No kinds found in ${KINDS_FILE}`);
const slug = (text) =>
  text
    .toLowerCase()
    .replace(/[’']/g, '')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-|-$/g, '');

const made = [];
for (const file of (await fs.readdir(folder)).sort()) {
  if (!/\.png$/i.test(file)) continue;
  const kind = slug(file.replace(/\.png$/i, ''));
  if (!kinds.has(kind)) {
    console.warn(`Skipped ${file}: no kind is named so (${[...kinds].join(', ')})`);
    continue;
  }
  // Its shape alone: white, the haze gone, and the box of what's drawn
  const { data, info } = await sharp(path.join(folder, file)).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
  let left = info.width;
  let top = info.height;
  let right = -1;
  let bottom = -1;
  for (let i = 0; i < data.length; i += 4) {
    const a = data[i + 3];
    const l = lightness(data[i], data[i + 1], data[i + 2]);
    const light = l <= DARK ? 0 : l >= LIGHT ? 1 : (l - DARK) / (LIGHT - DARK);
    const shown = Math.round((a <= FAINT ? 0 : a >= SOLID ? 255 : ((a - FAINT) * 255) / (SOLID - FAINT)) * light);
    data[i] = 255;
    data[i + 1] = 255;
    data[i + 2] = 255;
    data[i + 3] = shown;
    if (shown >= DRAWN) {
      const x = (i / 4) % info.width;
      const y = Math.floor(i / 4 / info.width);
      left = Math.min(left, x);
      right = Math.max(right, x);
      top = Math.min(top, y);
      bottom = Math.max(bottom, y);
    }
  }
  if (right < 0) {
    console.warn(`Skipped ${file}: nothing drawn`);
    continue;
  }
  // Cut to it, with its smooth edges, in the middle of the square
  const edge = 2;
  left = Math.max(0, left - edge);
  top = Math.max(0, top - edge);
  right = Math.min(info.width - 1, right + edge);
  bottom = Math.min(info.height - 1, bottom + edge);
  const name = `${kind}.webp`;
  await fs.mkdir(OUT, { recursive: true });
  await sharp(data, { raw: { width: info.width, height: info.height, channels: 4 } })
    .extract({ left, top, width: right - left + 1, height: bottom - top + 1 })
    .resize(SIZE, SIZE, { fit: 'contain', background: { r: 255, g: 255, b: 255, alpha: 0 } })
    .webp({ lossless: true })
    .toFile(path.join(OUT, name));
  made.push({ kind, name });
  console.log(`${file} → ${name}`);
}

// Icons of kinds whose picture has gone from the folder
for (const file of await fs.readdir(OUT).catch(() => [])) {
  if (file.endsWith('.webp') && !made.some((entry) => entry.name === file)) {
    await fs.unlink(path.join(OUT, file));
    console.log(`Deleted ${file}`);
  }
}

const lines = made.map((entry) => `  '${entry.kind}': new URL('../../assets/map/landmarkIcons/${entry.name}', import.meta.url).href,`);
await fs.writeFile(
  LIST_FILE,
  `// GENERATED by images/src/tools/landmark-icons.mjs from the user's landmark icons: don't edit it,
// re-run the tool. Each kind of place with a picture of its own (landmarkIconKinds.js), by
// address: a white shape on a see-through ground, coloured by a mask (LandmarkKindIcon).
export const LANDMARK_ICON_FILES = Object.freeze({
${lines.join('\n')}
});
`,
);
console.log(`${made.length} icons, listed in ${path.relative(ROOT, LIST_FILE)}`);
