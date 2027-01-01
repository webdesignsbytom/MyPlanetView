// The showcase account's own pictures (20 Dec 2026, the user's wish: an account set up to take
// photos of every page for promo, with "some real photos with people in them"): photos of
// people on their travels, and the passport photos, made ready for `npm run seed:showcase`
// (server/prisma/seed/showcase.js). The pictures stay outside the repo (the repo is public and
// their rights aren't sorted yet): in the user's Design Files, `showcase-photos/`, with
//   people/<name>.jpg        photos from travels (the seed's data names them `people/<name>`)
//   places/<slug>.jpg        the demo map's own pictures of landmarks, by the landmark's slug,
//                            each public domain or CC0 (26 Dec 2026: in place of the Commons
//                            pictures that need a credit; the seed's SHOWCASE_PLACE_PICTURES)
//   passport/<name>.jpg|png  passport photos: hannah, ben, joel, claire (optional)
// From the repo root (reads no env file):
//   node images/src/tools/showcase-photos.mjs "<showcase-photos folder>"
// It writes, beside them, people/web/ and places/web/ <name>-thumb.webp (400 wide), <name>-display.webp (its
// own width, at most 2,400: the seed keeps it as the display copy and the original, sharp on
// a 2x screenshot) and passport/web/<name>.webp (900 × 1,200, cut to a passport photo's shape
// round the face). A picture already made is made again only when its source is newer.
import { mkdir, readdir, stat } from 'node:fs/promises';
import { join, parse } from 'node:path';
import sharp from 'sharp';

const THUMB_WIDTH = 400;
const DISPLAY_MAX = 2400;
const PASSPORT = { width: 900, height: 1200 };
const PICTURE = /\.(jpe?g|png|webp)$/i;

const newer = async (source, made) => {
  try {
    return (await stat(source)).mtimeMs > (await stat(made)).mtimeMs;
  } catch {
    return true;
  }
};

async function pictures(folder) {
  try {
    // A name starting with _ is the folder's own (a contact sheet), never a photo
    return (await readdir(folder)).filter((name) => PICTURE.test(name) && !name.startsWith('_'));
  } catch {
    return [];
  }
}

// The photos of people or the place pictures (`kind`: their folder's name)
async function travelPhotos(root, kind) {
  const folder = join(root, kind);
  const out = join(folder, 'web');
  await mkdir(out, { recursive: true });
  let made = 0;
  for (const file of await pictures(folder)) {
    const { name } = parse(file);
    const source = join(folder, file);
    const display = join(out, `${name}-display.webp`);
    if (!(await newer(source, display))) continue;
    const picture = sharp(source).rotate();
    await picture.clone().resize({ width: DISPLAY_MAX, withoutEnlargement: true }).webp({ quality: 84 }).toFile(display);
    await picture.clone().resize({ width: THUMB_WIDTH }).webp({ quality: 80 }).toFile(join(out, `${name}-thumb.webp`));
    made += 1;
  }
  return made;
}

async function passports(root) {
  const folder = join(root, 'passport');
  const files = await pictures(folder);
  if (!files.length) return 0;
  const out = join(folder, 'web');
  await mkdir(out, { recursive: true });
  let made = 0;
  for (const file of files) {
    const { name } = parse(file);
    const source = join(folder, file);
    const target = join(out, `${name.toLowerCase()}.webp`);
    if (!(await newer(source, target))) continue;
    await sharp(source).rotate().resize({ ...PASSPORT, fit: 'cover', position: sharp.strategy.attention }).webp({ quality: 86 }).toFile(target);
    made += 1;
  }
  return made;
}

async function main() {
  const root = process.argv[2];
  if (!root) throw new Error('Give the folder: node images/src/tools/showcase-photos.mjs "<showcase-photos folder>"');
  const madePeople = await travelPhotos(root, 'people');
  const madePlaces = await travelPhotos(root, 'places');
  const madePassports = await passports(root);
  const count = (n, what) => `${n} ${what}${n === 1 ? '' : 's'}`;
  console.log(`Made ${count(madePeople, 'people photo')}, ${count(madePlaces, 'place picture')} and ${count(madePassports, 'passport photo')} (the rest were up to date)`);
}

main().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
