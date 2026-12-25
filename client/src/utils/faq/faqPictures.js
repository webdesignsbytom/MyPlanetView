// The FAQ page's pictures (17 Dec 2026, the user's design: its top in the bucket list's look,
// with three prints that are "photos of the website", a fourth on 19 Dec 2026, the user's wish:
// "4 photos with another one taken from the map page of anything for now"; its closing banner's
// photo, a sunset at Papahānaumokuākea, went on 20 Dec 2026, when every page's banner back to the
// map took a photo of a map, common/CallToAction). Plain
// files built into the site with the page. The page is eager, so only their addresses are in its
// code.
// The site's own pictures: crops of mock mode with the menus put away, 2:1, made by
// images/src/tools/faq-pictures.mjs (3 Dec 2026)
import planAvif480 from '@/assets/faq/plan-480.avif';
import planAvif960 from '@/assets/faq/plan-960.avif';
import planWebp480 from '@/assets/faq/plan-480.webp';
import planWebp960 from '@/assets/faq/plan-960.webp';
import passportAvif480 from '@/assets/faq/passport-480.avif';
import passportAvif960 from '@/assets/faq/passport-960.avif';
import passportWebp480 from '@/assets/faq/passport-480.webp';
import passportWebp960 from '@/assets/faq/passport-960.webp';
import countryMapAvif480 from '@/assets/faq/country-map-480.avif';
import countryMapAvif960 from '@/assets/faq/country-map-960.avif';
import countryMapWebp480 from '@/assets/faq/country-map-480.webp';
import countryMapWebp960 from '@/assets/faq/country-map-960.webp';
import wholeWorldAvif480 from '@/assets/faq/whole-world-480.avif';
import wholeWorldAvif960 from '@/assets/faq/whole-world-960.avif';
import wholeWorldWebp480 from '@/assets/faq/whole-world-480.webp';
import wholeWorldWebp960 from '@/assets/faq/whole-world-960.webp';
import { printPicture } from '@/utils/layout/heroPrints';

/**
 * The hero's four prints, the first in front (bottom right): the United States on its own map, the
 * passport open at France, Settings open at Plan (top right; Europe on the world map until 25 Dec
 * 2026, the user's choice, then swapped with the United States the same day, the user's wish) and
 * the whole world as the map page opens (a stand-in for now, the user's word). Changing one: put
 * its files in src/assets/faq/, then change the keys and imports.
 */
export const FAQ_HERO_KEYS = Object.freeze(['country-map', 'passport', 'plan', 'whole-world']);

const FILES = {
  plan: { 480: [planAvif480, planWebp480], 960: [planAvif960, planWebp960] },
  passport: { 480: [passportAvif480, passportWebp480], 960: [passportAvif960, passportWebp960] },
  'country-map': { 480: [countryMapAvif480, countryMapWebp480], 960: [countryMapAvif960, countryMapWebp960] },
  'whole-world': { 480: [wholeWorldAvif480, wholeWorldWebp480], 960: [wholeWorldAvif960, wholeWorldWebp960] },
};

/** The hero's four prints, front first, each `{ key, avif, webp, src }`. */
export const faqHeroPictures = () => FAQ_HERO_KEYS.map((key) => printPicture(key, FILES[key]));
