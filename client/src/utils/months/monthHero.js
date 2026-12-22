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
