// The challenges pages' photos (19 Dec 2026, the user's wish: "a header like about"; a third the
// same day, the user's wish: "i want 3 photos"; a fourth on 20 Dec 2026, the user's wish: "i need a
// 4th image in the row"): a race round the world. Left to right, the Mongol Rally's cars at sunset
// (20 Dec 2026, the user's own photo, in the Great Wall's place), hot air balloons over Cappadocia
// (20 Dec 2026, the user's pick, in the Okavango Delta's place: warm, and a sky full of them
// racing), a rally car at the Genghis Khan statue (20 Dec 2026, the user's own photo, in Uluru's
// place) and a zipline over the jungle (the user's Pexels download). Plain files built into the
// site with the pages, never fetched from the bucket, converted once to AVIF (4:2:0, quality 55)
// and WebP (quality 80) at 640 and 1200 wide: the rally photos cut to 3:2 from the user's own
// (their folder Design Files/MyPlanetView/Images, mongol-rally-cars-and-travel-cropped.jpg and
// mongolia-rally-travel-with-statue.jpg), the balloons from the user's Pixabay download (1920 ×
// 1280, already 3:2), the zipline cut to 3:2 from the user's Pexels download (4898 × 2965), softened
// a little (blur 0.6) and at AVIF 45, WebP 72, as the jungle's leaves made it four times the
// others' weight. Pixabay's and Pexels' licences ask for no credit. A test checks each one needs
// none, so the pages need no credit line; the credits page lists them by their own credits
// (CHALLENGES_OWN_PHOTOS), the user's own as the site's, all rights reserved.
import rallyCars640Avif from '@/assets/challenges/mongol-rally-cars-640.avif';
import rallyCars640Webp from '@/assets/challenges/mongol-rally-cars-640.webp';
import rallyCars1200Avif from '@/assets/challenges/mongol-rally-cars-1200.avif';
import rallyCars1200Webp from '@/assets/challenges/mongol-rally-cars-1200.webp';
import balloons640Avif from '@/assets/challenges/cappadocia-balloons-640.avif';
import balloons640Webp from '@/assets/challenges/cappadocia-balloons-640.webp';
import balloons1200Avif from '@/assets/challenges/cappadocia-balloons-1200.avif';
import balloons1200Webp from '@/assets/challenges/cappadocia-balloons-1200.webp';
import rallyStatue640Avif from '@/assets/challenges/mongol-rally-statue-640.avif';
import rallyStatue640Webp from '@/assets/challenges/mongol-rally-statue-640.webp';
import rallyStatue1200Avif from '@/assets/challenges/mongol-rally-statue-1200.avif';
import rallyStatue1200Webp from '@/assets/challenges/mongol-rally-statue-1200.webp';
import zipline640Avif from '@/assets/challenges/jungle-zipline-640.avif';
import zipline640Webp from '@/assets/challenges/jungle-zipline-640.webp';
import zipline1200Avif from '@/assets/challenges/jungle-zipline-1200.avif';
import zipline1200Webp from '@/assets/challenges/jungle-zipline-1200.webp';
import { CompanyName } from '@/utils/constants/constants';
import marathon640Avif from '@/assets/challenges/brussels-marathon-640.avif';
import marathon640Webp from '@/assets/challenges/brussels-marathon-640.webp';
import marathon1200Avif from '@/assets/challenges/brussels-marathon-1200.avif';
import marathon1200Webp from '@/assets/challenges/brussels-marathon-1200.webp';
import snowboarder640Avif from '@/assets/challenges/mountain-snowboarder-640.avif';
import snowboarder640Webp from '@/assets/challenges/mountain-snowboarder-640.webp';
import snowboarder1200Avif from '@/assets/challenges/mountain-snowboarder-1200.avif';
import snowboarder1200Webp from '@/assets/challenges/mountain-snowboarder-1200.webp';
import { printPicture } from '@/utils/layout/heroPrints';

/**
 * The header's four prints, left to right: each by its landmark photo's slug, or by a key of its
 * own where its photo is no landmark's (CHALLENGES_OWN_PHOTOS; all four now).
 */
export const CHALLENGES_HERO_SLUGS = Object.freeze(['mongol-rally-cars', 'cappadocia-balloons', 'mongol-rally-statue', 'jungle-zipline']);
// The user's own photos' licence, as the credits page shows it: theirs, not free to reuse
export const OUR_LICENCE = 'All rights reserved';

/**
 * The prints whose photo is no landmark's, each with its own credit (the credits page's): key →
 * { title, author, licence, source }. The user's own photos are `ours`, the site's, all rights
 * reserved, and left off the credits page.
 */
export const CHALLENGES_OWN_PHOTOS = Object.freeze({
  'mongol-rally-cars': Object.freeze({ title: 'Mongol Rally cars at sunset', author: CompanyName, licence: OUR_LICENCE, ours: true }),
  'cappadocia-balloons': Object.freeze({
    title: 'Hot air balloons over Cappadocia',
    author: 'seminpaek',
    licence: 'Pixabay Content License',
    source: 'https://pixabay.com/photos/hot-air-balloon-7217175/',
  }),
  'mongol-rally-statue': Object.freeze({ title: 'A Mongol Rally car at the Genghis Khan statue', author: CompanyName, licence: OUR_LICENCE, ours: true }),
  'jungle-zipline': Object.freeze({
    title: 'A zipline over the jungle',
    author: 'jcarlospt',
    licence: 'Pexels License',
    source: 'https://www.pexels.com/photo/23696872/',
  }),
});

const FILES = {
  'mongol-rally-cars': { 640: [rallyCars640Avif, rallyCars640Webp], 1200: [rallyCars1200Avif, rallyCars1200Webp] },
  'cappadocia-balloons': { 640: [balloons640Avif, balloons640Webp], 1200: [balloons1200Avif, balloons1200Webp] },
  'mongol-rally-statue': { 640: [rallyStatue640Avif, rallyStatue640Webp], 1200: [rallyStatue1200Avif, rallyStatue1200Webp] },
  'jungle-zipline': { 640: [zipline640Avif, zipline640Webp], 1200: [zipline1200Avif, zipline1200Webp] },
};

/** The header's four prints, `{ key, avif, webp, src }` each, left to right. */
export const challengesHeroPictures = () => CHALLENGES_HERO_SLUGS.map((slug) => printPicture(slug, FILES[slug]));

/**
 * The two prints above "How challenges work" (21 Dec 2026, the user's wish: "two images just like
 * the about page hero, with the stamps"), left then right, each `{ key, files, title, author,
 * licence, source }`: runners in the Brussels marathon, CC0 from Wikimedia Commons (Unsplash's),
 * and a snowboarder resting on a snowy mountain top, the user's Pixabay download (21 Dec 2026, the
 * user's wish, in an expedition's boat passing an iceberg's place), the page's own (the same day,
 * the user's word: "cant use these 2 images on the challenges page cos we already use them on other
 * pages": Vs mode's friends and the bucket list's skydive were here). The marathon a 1920 px copy
 * cut to 3:2 from the middle, its crowd softened a little (blur 0.6) at AVIF 45, WebP 72, as the
 * zipline's, its detail making it far heavier than the others; the snowboarder whole (5205 × 3470,
 * already 3:2) at AVIF 55 (4:2:0), WebP 80; each at 640 and 1200 wide. The red "Game on" postmark
 * on the right print's top corner sits on the snowboarder's pale sky, and the green "First place"
 * half over the left one's top edge on the street's sky. Neither licence asks for a credit, so no
 * credit line; the credits page lists them here too.
 */
export const CHALLENGES_BAND_PHOTOS = Object.freeze([
  Object.freeze({
    key: 'brussels-marathon',
    files: { 640: [marathon640Avif, marathon640Webp], 1200: [marathon1200Avif, marathon1200Webp] },
    title: 'Runners in the Brussels marathon',
    author: 'Martins Zemlickis',
    licence: 'CC0',
    source: 'https://commons.wikimedia.org/wiki/File:Brussels_marathon_runners_(Unsplash).jpg',
  }),
  Object.freeze({
    key: 'mountain-snowboarder',
    files: { 640: [snowboarder640Avif, snowboarder640Webp], 1200: [snowboarder1200Avif, snowboarder1200Webp] },
    title: 'A snowboarder resting on a snowy mountain top',
    author: 'mzarkova',
    licence: 'Pixabay Content License',
    source: 'https://pixabay.com/photos/woman-2982387/',
  }),
]);

/** The two prints above the questions, `{ key, avif, webp, src }` each, left first. */
export const challengesBandPictures = () => CHALLENGES_BAND_PHOTOS.map((photo) => printPicture(photo.key, photo.files));
