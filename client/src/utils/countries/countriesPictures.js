// The country guides' index photos (/countries; 19 Dec 2026, the user's wish: "match the cool new
// style"): Westminster (Big Ben), Paraty and Ayutthaya, in Europe, South America and Asia, as
// the header's three prints (the same day, the user's wish: "3 images ... all at different
// angles"), and Virginia Falls in Nahanni on the closing banner. Plain files built into the site
// with the page, never fetched from the bucket, converted once from their postcard copies
// (assets/media/postcardPhotos/<slug>-1200.webp) to AVIF (4:2:0) and WebP at 640 and 1200 wide.
// All public domain (utils/map/landmarkPhotos.js holds each one's licence; a test checks), so the
// page needs no credit line; the credits page lists them.
import westminster640Avif from '@/assets/countries/westminster-640.avif';
import westminster640Webp from '@/assets/countries/westminster-640.webp';
import westminster1200Avif from '@/assets/countries/westminster-1200.avif';
import westminster1200Webp from '@/assets/countries/westminster-1200.webp';
import paraty640Avif from '@/assets/countries/paraty-640.avif';
import paraty640Webp from '@/assets/countries/paraty-640.webp';
import paraty1200Avif from '@/assets/countries/paraty-1200.avif';
import paraty1200Webp from '@/assets/countries/paraty-1200.webp';
import ayutthaya640Avif from '@/assets/countries/ayutthaya-640.avif';
import ayutthaya640Webp from '@/assets/countries/ayutthaya-640.webp';
import ayutthaya1200Avif from '@/assets/countries/ayutthaya-1200.avif';
import ayutthaya1200Webp from '@/assets/countries/ayutthaya-1200.webp';
import nahanni640Avif from '@/assets/countries/nahanni-640.avif';
import nahanni640Webp from '@/assets/countries/nahanni-640.webp';
import nahanni1200Avif from '@/assets/countries/nahanni-1200.avif';
import nahanni1200Webp from '@/assets/countries/nahanni-1200.webp';
import { printPicture } from '@/utils/layout/heroPrints';

/** The header's three prints, left to right (the middle one in front), by their landmark photos' slugs. */
export const COUNTRIES_HERO_SLUGS = Object.freeze(['westminster-palace-and-abbey', 'paraty-and-ilha-grande', 'historic-city-of-ayutthaya']);
/** The closing banner's photo, by its landmark photo's slug. */
export const COUNTRIES_BANNER_SLUG = 'nahanni-national-park';

const FILES = {
  'westminster-palace-and-abbey': { 640: [westminster640Avif, westminster640Webp], 1200: [westminster1200Avif, westminster1200Webp] },
  'paraty-and-ilha-grande': { 640: [paraty640Avif, paraty640Webp], 1200: [paraty1200Avif, paraty1200Webp] },
  'historic-city-of-ayutthaya': { 640: [ayutthaya640Avif, ayutthaya640Webp], 1200: [ayutthaya1200Avif, ayutthaya1200Webp] },
  'nahanni-national-park': { 640: [nahanni640Avif, nahanni640Webp], 1200: [nahanni1200Avif, nahanni1200Webp] },
};

/** The header's three prints, `{ key, avif, webp, src }` each, left first. */
export const countriesHeroPictures = () => COUNTRIES_HERO_SLUGS.map((slug) => printPicture(slug, FILES[slug]));

/** The closing banner's photo, as CallToAction's `picture` takes it. */
export const countriesBannerPicture = () => printPicture(COUNTRIES_BANNER_SLUG, FILES[COUNTRIES_BANNER_SLUG]);
