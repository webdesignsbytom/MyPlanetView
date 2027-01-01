// The chapter icons of Life's One Shots (17 Dec 2026, the user's redesign: a chapter index, each
// group with its own icon): the user's own pictures, one PNG per group named as the group's
// heading is ("on-safari.png", "the-cold-north-and-south.png", "water-and-ice.png"…; the headings
// are GROUP_LABELS in client/src/utils/oneShots/oneShotWords.js), or as NAMED says, drawn in any
// colour on a transparent ground.
//
// From the repo root, after the folder changes:
//   node images/src/tools/one-shot-icons.mjs "<folder of the PNGs>"
// It reads no env file. Each picture is cut to what's drawn, put in the middle of a square
// 128 px across and kept as its shape alone (white where drawn, see-through elsewhere, the faint
// haze some carry under their see-through parts dropped: the globe's land), so the
// site colours it with a mask in the look's own gold (OneShotGroupIcon). It writes
// client/src/assets/oneShots/groups/<list>-<group>.webp and the generated
// client/src/utils/oneShots/oneShotGroupIcons.js, and deletes the icons of groups no longer in
// the folder. A group with no picture keeps its Font Awesome stand-in.
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const WORDS = path.join(ROOT, 'client/src/utils/oneShots/oneShotWords.js');
const OUT = path.join(ROOT, 'client/src/assets/oneShots/groups');
const LIST_FILE = path.join(ROOT, 'client/src/utils/oneShots/oneShotGroupIcons.js');
const SIZE = 128;
// See-through levels: at or under FAINT gone (the pictures carry a faint haze there, the globe's
// land filled with it, 13% of the picture), from SOLID up wholly drawn, between them smooth
// edges. What's drawn is the box of the pixels at least half drawn
const FAINT = 40;
const SOLID = 200;
const DRAWN = 128;

// The user's pictures named for what they show, not their group's heading (17 Dec 2026, the
// second lot: every group of Nature's wonders and Journeys and feats), by the slug of the name
const NAMED = Object.freeze({
  'antique-gold-crescent-moon-7': 'WONDERS:sky',
  'minimal-antique-gold-volcano-icon-3': 'WONDERS:volcanoes',
  'three-stacked-water-waves-5': 'WONDERS:water',
  'antique-gold-pine-tree-icon-10': 'WONDERS:land',
  'antique-gold-passenger-train-icon-8': 'JOURNEYS:rail',
  'walking-hiker-with-backpack-6': 'JOURNEYS:foot',
  'golden-road-perspective-icon-9': 'JOURNEYS:road',
  'antique-gold-ship-bow-icon-1': 'JOURNEYS:water',
  'antique-gold-earth-globe-icon-4': 'JOURNEYS:lines',
  'parachutist-under-a-golden-canopy-2': 'JOURNEYS:thrills',
  // 25 Dec 2026, the nudibranchs' chapter
  'golden-nudibranch-emblem': 'WILDLIFE:nudibranchs',
});

const folder = process.argv[2];
if (!folder) {
  console.error('Usage: node images/src/tools/one-shot-icons.mjs "<folder of the PNGs>"');
  process.exit(1);
}

// The groups' headings, read from the client's words: `'WILDLIFE:safari': 'On safari'`
const words = await fs.readFile(WORDS, 'utf8');
const labels = [...words.matchAll(/'([A-Z]+):([a-z]+)': '([^']+)'/g)].map(([, list, group, label]) => ({ list, group, label }));
if (!labels.length) throw new Error(`No group headings found in ${WORDS}`);
const slug = (text) =>
  text
    .toLowerCase()
    .replace(/[’']/g, '')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-|-$/g, '');
const bySlug = new Map(labels.map((entry) => [slug(entry.label), entry]));
const byId = new Map(labels.map((entry) => [`${entry.list}:${entry.group}`, entry]));
for (const [name, id] of Object.entries(NAMED)) {
  if (!byId.has(id)) throw new Error(`NAMED ${name}: no group ${id}`);
  bySlug.set(name, byId.get(id));
}

const made = [];
for (const file of (await fs.readdir(folder)).sort()) {
  if (!/\.png$/i.test(file)) continue;
  const entry = bySlug.get(slug(file.replace(/\.png$/i, '')));
  if (!entry) {
    console.warn(`Skipped ${file}: no group is headed so (${[...bySlug.keys()].join(', ')})`);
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
    const shown = a <= FAINT ? 0 : a >= SOLID ? 255 : Math.round(((a - FAINT) * 255) / (SOLID - FAINT));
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
  const name = `${entry.list.toLowerCase()}-${entry.group}.webp`;
  await fs.mkdir(OUT, { recursive: true });
  await sharp(data, { raw: { width: info.width, height: info.height, channels: 4 } })
    .extract({ left, top, width: right - left + 1, height: bottom - top + 1 })
    .resize(SIZE, SIZE, { fit: 'contain', background: { r: 255, g: 255, b: 255, alpha: 0 } })
    .webp({ lossless: true })
    .toFile(path.join(OUT, name));
  made.push({ ...entry, name });
  console.log(`${file} → ${name}`);
}

// Icons of groups whose picture has gone from the folder
for (const file of await fs.readdir(OUT).catch(() => [])) {
  if (file.endsWith('.webp') && !made.some((entry) => entry.name === file)) {
    await fs.unlink(path.join(OUT, file));
    console.log(`Deleted ${file}`);
  }
}

const lines = made.map((entry) => `  '${entry.list}:${entry.group}': new URL('../../assets/oneShots/groups/${entry.name}', import.meta.url).href,`);
await fs.writeFile(
  LIST_FILE,
  `// GENERATED by images/src/tools/one-shot-icons.mjs from the user's chapter icons: don't edit it,
// re-run the tool. Each group of Life's One Shots with a picture of its own (\`<list>:<group>\`),
// by address: a white shape on a see-through ground, coloured by a mask (OneShotGroupIcon).
export const ONE_SHOT_GROUP_ICONS = Object.freeze({
${lines.join('\n')}
});
`,
);
console.log(`${made.length} icons, listed in ${path.relative(ROOT, LIST_FILE)}`);
