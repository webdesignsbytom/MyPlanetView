// The FAQ page's pictures (17 Dec 2026, the user's design: its top in the bucket list's look,
// with three prints that are "photos of the website", and a photo in its closing banner). Plain
// files built into the site with the page. The page is eager, so only their addresses are in its
// code.
// The site's own pictures: crops of mock mode with the menus put away, 2:1, made by
// images/src/tools/faq-pictures.mjs (3 Dec 2026)
import worldMapAvif480 from '@/assets/faq/world-map-480.avif';
import worldMapAvif960 from '@/assets/faq/world-map-960.avif';
import worldMapWebp480 from '@/assets/faq/world-map-480.webp';
import worldMapWebp960 from '@/assets/faq/world-map-960.webp';
import passportAvif480 from '@/assets/faq/passport-480.avif';
import passportAvif960 from '@/assets/faq/passport-960.avif';
import passportWebp480 from '@/assets/faq/passport-480.webp';
import passportWebp960 from '@/assets/faq/passport-960.webp';
import countryMapAvif480 from '@/assets/faq/country-map-480.avif';
import countryMapAvif960 from '@/assets/faq/country-map-960.avif';
import countryMapWebp480 from '@/assets/faq/country-map-480.webp';
import countryMapWebp960 from '@/assets/faq/country-map-960.webp';
// The banner's photo, converted once from its postcard copy (assets/media/postcardPhotos/
// tasmanian-wilderness-1200.webp) to AVIF (4:2:0) and WebP at 640 and 1200 wide
import tasmania640Avif from '@/assets/faq/tasmanian-wilderness-640.avif';
import tasmania640Webp from '@/assets/faq/tasmanian-wilderness-640.webp';
import tasmania1200Avif from '@/assets/faq/tasmanian-wilderness-1200.avif';
import tasmania1200Webp from '@/assets/faq/tasmanian-wilderness-1200.webp';
import { printPicture } from '@/utils/layout/heroPrints';

/**
 * The hero's three prints, the first in front: Europe on the world map, the passport open at
 * France and the United States on its own map. The banner's photo is Cradle Mountain over its
 * lake, in the Tasmanian Wilderness: public domain, as the page shows no credit line (a test
 * checks). Changing one: put its files in src/assets/faq/, then change the keys and imports.
 */
export const FAQ_HERO_KEYS = Object.freeze(['world-map', 'passport', 'country-map']);
export const FAQ_BANNER_SLUG = 'tasmanian-wilderness';

const FILES = {
  'world-map': { 480: [worldMapAvif480, worldMapWebp480], 960: [worldMapAvif960, worldMapWebp960] },
  passport: { 480: [passportAvif480, passportWebp480], 960: [passportAvif960, passportWebp960] },
  'country-map': { 480: [countryMapAvif480, countryMapWebp480], 960: [countryMapAvif960, countryMapWebp960] },
  'tasmanian-wilderness': { 640: [tasmania640Avif, tasmania640Webp], 1200: [tasmania1200Avif, tasmania1200Webp] },
};

/** The hero's three prints, front first, each `{ key, avif, webp, src }`. */
export const faqHeroPictures = () => FAQ_HERO_KEYS.map((key) => printPicture(key, FILES[key]));

/** The closing banner's photo, `{ key, avif, webp, src }`. */
export const faqBannerPicture = () => printPicture(FAQ_BANNER_SLUG, FILES[FAQ_BANNER_SLUG]);
