// The FAQ page's pictures (17 Dec 2026, the user's design: its top in the bucket list's look,
// with three prints that are "photos of the website", a fourth on 19 Dec 2026, the user's wish:
// "4 photos with another one taken from the map page of anything for now", and a photo in its
// closing banner). Plain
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
import wholeWorldAvif480 from '@/assets/faq/whole-world-480.avif';
import wholeWorldAvif960 from '@/assets/faq/whole-world-960.avif';
import wholeWorldWebp480 from '@/assets/faq/whole-world-480.webp';
import wholeWorldWebp960 from '@/assets/faq/whole-world-960.webp';
// The banner's photo, converted once from its postcard copy (assets/media/postcardPhotos/
// papahanaumokuakea-1200.webp) to AVIF (4:2:0) and WebP at 640 and 1200 wide
import banner640Avif from '@/assets/faq/papahanaumokuakea-640.avif';
import banner640Webp from '@/assets/faq/papahanaumokuakea-640.webp';
import banner1200Avif from '@/assets/faq/papahanaumokuakea-1200.avif';
import banner1200Webp from '@/assets/faq/papahanaumokuakea-1200.webp';
import { printPicture } from '@/utils/layout/heroPrints';

/**
 * The hero's four prints, the first in front: Europe on the world map, the passport open at
 * France, the United States on its own map and the whole world as the map page opens (a stand-in
 * for now, the user's word). The banner's photo is the sun setting over the
 * sea at Papahānaumokuākea (19 Dec 2026, the user's wish: Cradle Mountain, there before, is never
 * to be used on the site again): public domain, as the page shows no credit line (a test checks).
 * Changing one: put its files in src/assets/faq/, then change the keys and imports.
 */
export const FAQ_HERO_KEYS = Object.freeze(['world-map', 'passport', 'country-map', 'whole-world']);
export const FAQ_BANNER_SLUG = 'papahanaumokuakea';

const FILES = {
  'world-map': { 480: [worldMapAvif480, worldMapWebp480], 960: [worldMapAvif960, worldMapWebp960] },
  passport: { 480: [passportAvif480, passportWebp480], 960: [passportAvif960, passportWebp960] },
  'country-map': { 480: [countryMapAvif480, countryMapWebp480], 960: [countryMapAvif960, countryMapWebp960] },
  'whole-world': { 480: [wholeWorldAvif480, wholeWorldWebp480], 960: [wholeWorldAvif960, wholeWorldWebp960] },
  papahanaumokuakea: { 640: [banner640Avif, banner640Webp], 1200: [banner1200Avif, banner1200Webp] },
};

/** The hero's four prints, front first, each `{ key, avif, webp, src }`. */
export const faqHeroPictures = () => FAQ_HERO_KEYS.map((key) => printPicture(key, FILES[key]));

/** The closing banner's photo, `{ key, avif, webp, src }`. */
export const faqBannerPicture = () => printPicture(FAQ_BANNER_SLUG, FILES[FAQ_BANNER_SLUG]);
