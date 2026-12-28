// The share pictures of the published guides (audit 2, 22 Dec 2026, E2; the SEO review of 19 Dec
// 2026, section 2.2): every public page used to share client/public/brand/og-default.jpg, and the
// country guides and month pages, the pages most likely to be shared, now get their own, 1200 × 630.
//
// - A country guide: its travel poster (the guide's own, its first in client/src/utils/map/posterData.js),
//   framed in the atlas cream, over a blurred and darkened band of the same poster.
// - A month page: three posters of its countries at their best, from the same place in the list
//   its top's prints start from (utils/months/monthHero.js), over the middle one's band.
// The posters, 800 × 1200, are the only pictures big enough: the landmark photos are 480 wide.
//
// Writes client/public/brand/countries/<slug>.jpg and client/public/brand/months/<slug>.jpg for the
// published pages (the checked guides, and the month pages a build has), and deletes any left from
// a page no longer published. Run it when a guide is checked (tests/unit/utils/seo/sharePictures.test.js
// fails until it's run). Reads only repo data.
//
// Run from the repo root:   node images/src/tools/guide-share-pictures.mjs [--check]
//   --check   writes nothing; exits 1 if a published page has no picture or one is left over
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import sharp from 'sharp';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const fromClient = (file) => import(pathToFileURL(join(root, 'client', file)).href);
const { publishedCountryContent } = await fromClient('scripts/country-pages.mjs');
const { publishedMonthPages } = await fromClient('scripts/month-pages.mjs');

const POSTERS = join(root, 'assets', 'media', 'visitCountryPosters');
const OUT = join(root, 'client', 'public', 'brand');
const WIDTH = 1200;
const HEIGHT = 630;
// The atlas cream (--atlas-cream, client/src/styles/index.css): a print's border
const CREAM = { r: 0xff, g: 0xed, b: 0xc9 };
const FRAME = 6;
const MONTH_POSTERS = 3;

// The first poster of each country, as posterData.js lists them ("the first is the main one")
const POSTER_BY_CODE = Object.fromEntries(
  [...readFileSync(join(root, 'client', 'src', 'utils', 'map', 'posterData.js'), 'utf8').matchAll(/^\s+([A-Z]{2}): \[\{ name: '([^']+)'/gm)].map(
    ([, code, name]) => [code, name],
  ),
);
const posterFile = (code) => {
  const name = POSTER_BY_CODE[code];
  const file = name && join(POSTERS, `${name}-800.webp`);
  return file && existsSync(file) ? file : null;
};

// A poster at `height`, framed in cream, as a PNG to lay down
async function framedPoster(file, height) {
  const inner = height - FRAME * 2;
  const poster = await sharp(file).resize({ height: inner }).toBuffer({ resolveWithObject: true });
  return {
    width: poster.info.width + FRAME * 2,
    input: await sharp({ create: { width: poster.info.width + FRAME * 2, height, channels: 3, background: CREAM } })
      .composite([{ input: poster.data, left: FRAME, top: FRAME }])
      .png()
      .toBuffer(),
  };
}

// The ground: the poster's middle, filling the picture, blurred and darkened
const ground = (file) =>
  sharp(file).resize(WIDTH, HEIGHT, { fit: 'cover', position: 'centre' }).blur(18).modulate({ brightness: 0.55 }).toBuffer();

async function picture(files) {
  const height = files.length === 1 ? HEIGHT - 30 : HEIGHT - 90;
  const posters = await Promise.all(files.map((file) => framedPoster(file, height)));
  const gap = 40;
  const across = posters.reduce((sum, poster) => sum + poster.width, 0) + gap * (posters.length - 1);
  let left = Math.round((WIDTH - across) / 2);
  const top = Math.round((HEIGHT - height) / 2);
  const layers = posters.map((poster) => {
    const layer = { input: poster.input, left, top };
    left += poster.width + gap;
    return layer;
  });
  return sharp(await ground(files[Math.floor(files.length / 2)]))
    .composite(layers)
    .jpeg({ quality: 82, mozjpeg: true })
    .toBuffer();
}

// A month's posters: its best countries, read from where its top's prints start (monthHero.js)
function monthPosters(page) {
  const best = page.picks.best;
  const start = best.length ? (page.month - 1) % best.length : 0;
  return [...best.slice(start), ...best.slice(0, start)].map((pick) => posterFile(pick.code)).filter(Boolean).slice(0, MONTH_POSTERS);
}

// A guide whose country has no poster (29 Dec 2026, the user's rule: posters only from the
// adventure-posters folder, so a few have none yet) shares the default picture
// (utils/seo/sharePictures.js), so it gets none of its own, and any it had goes
const wanted = [
  ...publishedCountryContent()
    .filter((page) => POSTER_BY_CODE[page.code])
    .map((page) => ({ folder: 'countries', slug: page.slug, files: [posterFile(page.code)].filter(Boolean) })),
  ...publishedMonthPages().map((page) => ({ folder: 'months', slug: page.slug, files: monthPosters(page) })),
];

const check = process.argv.includes('--check');
const problems = [];
for (const { folder, slug, files } of wanted) {
  const out = join(OUT, folder, `${slug}.jpg`);
  if (!files.length) {
    problems.push(`${folder}/${slug}: no poster to make it from`);
    continue;
  }
  if (check) {
    if (!existsSync(out)) problems.push(`${folder}/${slug}.jpg is missing`);
    continue;
  }
  mkdirSync(dirname(out), { recursive: true });
  await sharp(await picture(files)).toFile(out);
  console.log(`wrote brand/${folder}/${slug}.jpg`);
}

// Pictures of pages no longer published
for (const folder of ['countries', 'months']) {
  const dir = join(OUT, folder);
  if (!existsSync(dir)) continue;
  const keep = new Set(wanted.filter((page) => page.folder === folder).map((page) => `${page.slug}.jpg`));
  for (const file of readdirSync(dir).filter((name) => !keep.has(name))) {
    if (check) problems.push(`${folder}/${file} is left over`);
    else rmSync(join(dir, file));
  }
}

if (problems.length) {
  console.error(problems.join('\n'));
  process.exit(1);
}
console.log(check ? `${wanted.length} share pictures in place` : `${wanted.length} share pictures made`);
