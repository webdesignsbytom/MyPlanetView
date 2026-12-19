// The challenges pages' photos (19 Dec 2026, the user's wish: "a header like about"; a third the
// same day, the user's wish: "i want 3 photos"): the Great Wall at Badaling, hot air balloons over
// Cappadocia (20 Dec 2026, the user's pick, in the Okavango Delta's place: warm, and a sky full of
// them racing) and Uluru, for a race round the world. Plain files built into the site with the
// pages, never fetched from the bucket, converted once to AVIF (4:2:0, quality 55) and WebP
// (quality 80) at 640 and 1200 wide: the Great Wall and Uluru from their postcard copies
// (assets/media/postcardPhotos/<slug>-1200.webp), public domain (utils/map/landmarkPhotos.js holds
// each one's licence), the balloons from the user's Pixabay download (1920 × 1280, already 3:2),
// whose licence asks for no credit. A test checks each licence, so the pages need no credit line;
// the credits page lists them, the balloons by their own credit (CHALLENGES_OWN_PHOTOS).
import greatWall640Avif from '@/assets/challenges/great-wall-640.avif';
import greatWall640Webp from '@/assets/challenges/great-wall-640.webp';
import greatWall1200Avif from '@/assets/challenges/great-wall-1200.avif';
import greatWall1200Webp from '@/assets/challenges/great-wall-1200.webp';
import balloons640Avif from '@/assets/challenges/cappadocia-balloons-640.avif';
import balloons640Webp from '@/assets/challenges/cappadocia-balloons-640.webp';
import balloons1200Avif from '@/assets/challenges/cappadocia-balloons-1200.avif';
import balloons1200Webp from '@/assets/challenges/cappadocia-balloons-1200.webp';
import uluru640Avif from '@/assets/challenges/uluru-640.avif';
import uluru640Webp from '@/assets/challenges/uluru-640.webp';
import uluru1200Avif from '@/assets/challenges/uluru-1200.avif';
import uluru1200Webp from '@/assets/challenges/uluru-1200.webp';
import { printPicture } from '@/utils/layout/heroPrints';

/**
 * The header's three prints, left to right (the middle one in front): each by its landmark photo's
 * slug, or by a key of its own where its photo is no landmark's (CHALLENGES_OWN_PHOTOS).
 */
export const CHALLENGES_HERO_SLUGS = Object.freeze(['great-wall-of-china-badaling', 'cappadocia-balloons', 'uluru-kata-tjuta-national-park']);
/** The prints whose photo is no landmark's, each with its own credit (the credits page's): key → { title, author, licence, source }. */
export const CHALLENGES_OWN_PHOTOS = Object.freeze({
  'cappadocia-balloons': Object.freeze({
    title: 'Hot air balloons over Cappadocia',
    author: 'seminpaek',
    licence: 'Pixabay Content License',
    source: 'https://pixabay.com/photos/hot-air-balloon-7217175/',
  }),
});

const FILES = {
  'great-wall-of-china-badaling': { 640: [greatWall640Avif, greatWall640Webp], 1200: [greatWall1200Avif, greatWall1200Webp] },
  'cappadocia-balloons': { 640: [balloons640Avif, balloons640Webp], 1200: [balloons1200Avif, balloons1200Webp] },
  'uluru-kata-tjuta-national-park': { 640: [uluru640Avif, uluru640Webp], 1200: [uluru1200Avif, uluru1200Webp] },
};

/** The header's three prints, `{ key, avif, webp, src }` each, left to right. */
export const challengesHeroPictures = () => CHALLENGES_HERO_SLUGS.map((slug) => printPicture(slug, FILES[slug]));
