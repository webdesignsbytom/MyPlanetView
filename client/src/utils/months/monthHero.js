// A "Where to go in <month>" page's top (components/months/MonthPageHeader.jsx; 21 Dec 2026, the
// user's wish: "these pages need a hero like on the faq page"): which photos go on its prints.
import { festivalGuidePhoto, landmarkGuidePhoto } from '@/utils/countries/guidePhotos';
import { postersFor, posterUrl } from '@/utils/map/posterData';

// How many prints the top has (components/common/PrintsHero.jsx lays out two to four)
export const MONTH_HERO_PRINTS = 3;

/**
 * The photos for a month's top, from its countries at their best (`best`, the page's
 * `picks.best`, A to Z), front first, one per country: in front one of the month's festivals with
 * a photo (what the month is about), behind it the countries' best-known landmarks (scenes, where
 * a festival's photo may be a close-up), then their travel posters if still short. The list is
 * read from a place that moves with the `month` (1–12), so the months don't all open on the same
 * countries. Each `{ kind, code, key, item }`, `key` the festival's, the landmark's slug or the
 * poster's name. Pure.
 */
export function monthHeroChoices(best, month = 1, count = MONTH_HERO_PRINTS) {
  const start = best.length ? (month - 1) % best.length : 0;
  const order = [...best.slice(start), ...best.slice(0, start)];
  const chosen = [];
  const used = new Set();
  const take = (code, choice) => {
    if (chosen.length >= count || used.has(code) || !choice) return false;
    used.add(code);
    chosen.push({ code, ...choice });
    return true;
  };
  for (const pick of order) {
    const festival = (pick.festivals || []).find((item) => item.photo);
    if (festival && take(pick.code, { kind: 'festival', key: festival.key, item: festival })) break;
  }
  for (const pick of order) take(pick.code, pick.landmark?.photo ? { kind: 'landmark', key: pick.landmark.slug, item: pick.landmark } : null);
  for (const pick of order) {
    const [poster] = postersFor(pick.code);
    take(pick.code, poster ? { kind: 'poster', key: poster.name, item: poster } : null);
  }
  return chosen;
}

// A choice's files, as PrintsHero's `pictures` take them (utils/layout/heroPrints.js
// printPicture's shape): one copy of each, the guides' own
function pictureOf({ kind, key, item }) {
  if (kind === 'poster') {
    const webp = posterUrl(item.name, 'webp');
    return { key: `poster-${key}`, avif: posterUrl(item.name, 'avif'), webp, src: webp };
  }
  const photo = kind === 'festival' ? festivalGuidePhoto(item) : landmarkGuidePhoto(item);
  return { key: `${kind}-${key}`, avif: photo.avif, webp: photo.webp, src: photo.webp };
}

// How many country stamps the top has round its prints (21 Dec 2026, the user's wish: "put more
// stamps in the hero")
export const MONTH_HERO_STAMPS = 4;

/**
 * The countries whose stamps go on a month's top: its countries at their best with a stamp to
 * draw (`hasStamp`: one of the loading screen's, components/common/passportStampArt.jsx LOADING_STAMPS), read from the same place
 * as the photos (moving with the `month`), at most MONTH_HERO_STAMPS. Pure.
 */
export function monthHeroStamps(best, month = 1, hasStamp = () => true) {
  const start = best.length ? (month - 1) % best.length : 0;
  return [...best.slice(start), ...best.slice(0, start)]
    .map((pick) => pick.code)
    .filter(hasStamp)
    .slice(0, MONTH_HERO_STAMPS);
}

/** The month's top's pictures, front first (monthHeroChoices). */
export const monthHeroPictures = (best, month) => monthHeroChoices(best, month).map(pictureOf);

// The country stamps' spots round the three prints (21 Dec 2026, the user's wish: "put more stamps
// in the hero"), as the passport page's top scatters them: off the back left print's top corner onto
// the page, where the two prints behind meet, off the right print's foot onto the page, and off the
// front print's bottom corner. Those half on the page (`onPage`) are never in the cream ink, which
// vanishes on light mode's paper, and take the cream ink in dark mode (styles/prints.css
// .stamp-cream-in-dark)
export const MONTH_STAMP_SPOTS = Object.freeze([
  { rotate: -10, place: 'left-[-2%] top-[-4%] w-[27%]', onPage: true },
  { rotate: 8, place: 'left-[37%] top-0 w-[24%]', onPage: false },
  { rotate: 12, place: 'right-[-3%] top-[47%] w-[25%]', onPage: true },
  { rotate: -6, place: 'bottom-[-4%] right-[10%] w-[25%]', onPage: true },
]);
// Three inks for four spots: the one used twice on opposite corners (the first spot and the last),
// which ink that is turning with the month
const MONTH_STAMP_INKS = ['deep', 'orange', 'green'];
const inkAt = (spotIndex, month) => MONTH_STAMP_INKS[([0, 1, 2, 0][spotIndex] + month) % MONTH_STAMP_INKS.length];
// The shapes a stamp takes instead when its own is already on the top
const SPARE_SHAPES = ['oval', 'hexagon', 'rectangle', 'triangle', 'rosette', 'square'];

/**
 * Where a month's top puts each of its country stamps (`codes`, from monthHeroStamps), with the
 * stamps' data (`stampsByCode`, the loading screen's): each month starts at its own spot and ink,
 * its stamps tilted its own way,
 * so the twelve tops differ but each is always the same, and a stamp whose shape is already on the
 * top takes a spare one (23 Dec 2026, the user's wish: the daily landmark's mix of stamps, "we dont
 * want a pattern"). Pure.
 */
export function monthStampLayout(codes, month = 1, stampsByCode = new Map()) {
  const shapes = new Set();
  return codes
    .filter((code) => stampsByCode.has(code))
    .map((code, index) => {
      const own = stampsByCode.get(code);
      const shape = shapes.has(own.shape) ? SPARE_SHAPES.find((spare) => !shapes.has(spare)) : own.shape;
      shapes.add(shape);
      const spotIndex = (index + month - 1) % MONTH_STAMP_SPOTS.length;
      const spot = MONTH_STAMP_SPOTS[spotIndex];
      // Tilted one way in odd months and the other in even ones
      return { code, stamp: shape === own.shape ? own : { ...own, shape }, ink: inkAt(spotIndex, month), ...spot, rotate: month % 2 ? spot.rotate : -spot.rotate };
    });
}
