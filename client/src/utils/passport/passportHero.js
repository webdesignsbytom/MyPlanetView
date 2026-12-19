// The passport page's top (19 Dec 2026, the user's wish: "a hero like the bucket list page but
// with the drop down menu in the hero"): three landmark photos on prints (the third, Seville, the
// same day, the user's wish: "make it have 3 photos on the right"), plain files built into the
// site with the page, never fetched from the bucket, cut from their postcard copies
// (assets/media/postcardPhotos/) and saved as AVIF (4:2:0) and WebP at 640 and 1200 wide. All
// public domain, so the page needs no credit line (a test checks the licences, and the credits
// page lists them; utils/map/landmarkPhotos.js holds each one's author and licence).
import eiffel640Avif from '@/assets/passportHero/eiffel-tower-640.avif';
import eiffel640Webp from '@/assets/passportHero/eiffel-tower-640.webp';
import eiffel1200Avif from '@/assets/passportHero/eiffel-tower-1200.avif';
import eiffel1200Webp from '@/assets/passportHero/eiffel-tower-1200.webp';
import abuSimbel640Avif from '@/assets/passportHero/abu-simbel-640.avif';
import abuSimbel640Webp from '@/assets/passportHero/abu-simbel-640.webp';
import abuSimbel1200Avif from '@/assets/passportHero/abu-simbel-1200.avif';
import abuSimbel1200Webp from '@/assets/passportHero/abu-simbel-1200.webp';
import seville640Avif from '@/assets/passportHero/seville-640.avif';
import seville640Webp from '@/assets/passportHero/seville-640.webp';
import seville1200Avif from '@/assets/passportHero/seville-1200.avif';
import seville1200Webp from '@/assets/passportHero/seville-1200.webp';
import { printPicture } from '@/utils/layout/heroPrints';

/**
 * The three prints' landmarks, the front one first: the Eiffel Tower, low in the middle, then Abu
 * Simbel behind it on the right and Seville's cathedral and Alcázar behind it on the left.
 */
export const PASSPORT_HERO_SLUGS = Object.freeze(['eiffel-tower', 'nubian-monuments-abu-simbel', 'seville-cathedral-and-alcazar']);

const FILES = {
  'eiffel-tower': { 640: [eiffel640Avif, eiffel640Webp], 1200: [eiffel1200Avif, eiffel1200Webp] },
  'nubian-monuments-abu-simbel': { 640: [abuSimbel640Avif, abuSimbel640Webp], 1200: [abuSimbel1200Avif, abuSimbel1200Webp] },
  'seville-cathedral-and-alcazar': { 640: [seville640Avif, seville640Webp], 1200: [seville1200Avif, seville1200Webp] },
};

/** Each print's `{ key, avif, webp, src }` (`key` its landmark's slug), the front one first. */
export const passportHeroPictures = () => PASSPORT_HERO_SLUGS.map((slug) => printPicture(slug, FILES[slug]));

/** The top's words: the kicker, and the title card's subtitle, one sentence, so one line that wraps. */
export const PASSPORT_HERO_WORDS = Object.freeze({
  kicker: 'My Planet View · Passport',
  lines: ['A page for every country, in the order it was first visited, with a stamp for every landmark in the photos.'],
});
