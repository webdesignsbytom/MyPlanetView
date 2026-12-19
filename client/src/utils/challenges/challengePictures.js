// The challenges pages' photos (19 Dec 2026, the user's wish: "a header like about"; a third the
// same day, the user's wish: "i want 3 photos"): three landmarks on three continents, the Great
// Wall at Badaling, the Okavango Delta and Uluru, for a race round the world (the Okavango in
// place of Abu Simbel, which the passport page's top shows). Plain files built into the
// site with the pages, never fetched from the bucket, converted once from their postcard copies
// (assets/media/postcardPhotos/<slug>-1200.webp) to AVIF (4:2:0, quality 55) and WebP (quality 80)
// at 640 and 1200 wide. All public domain (utils/map/landmarkPhotos.js holds each one's licence; a
// test checks), so the pages need no credit line; the credits page lists them.
import greatWall640Avif from '@/assets/challenges/great-wall-640.avif';
import greatWall640Webp from '@/assets/challenges/great-wall-640.webp';
import greatWall1200Avif from '@/assets/challenges/great-wall-1200.avif';
import greatWall1200Webp from '@/assets/challenges/great-wall-1200.webp';
import okavango640Avif from '@/assets/challenges/okavango-640.avif';
import okavango640Webp from '@/assets/challenges/okavango-640.webp';
import okavango1200Avif from '@/assets/challenges/okavango-1200.avif';
import okavango1200Webp from '@/assets/challenges/okavango-1200.webp';
import uluru640Avif from '@/assets/challenges/uluru-640.avif';
import uluru640Webp from '@/assets/challenges/uluru-640.webp';
import uluru1200Avif from '@/assets/challenges/uluru-1200.avif';
import uluru1200Webp from '@/assets/challenges/uluru-1200.webp';
import { printPicture } from '@/utils/layout/heroPrints';

/** The header's three prints, left to right, by their landmark photos' slugs. */
export const CHALLENGES_HERO_SLUGS = Object.freeze(['great-wall-of-china-badaling', 'okavango-delta', 'uluru-kata-tjuta-national-park']);

const FILES = {
  'great-wall-of-china-badaling': { 640: [greatWall640Avif, greatWall640Webp], 1200: [greatWall1200Avif, greatWall1200Webp] },
  'okavango-delta': { 640: [okavango640Avif, okavango640Webp], 1200: [okavango1200Avif, okavango1200Webp] },
  'uluru-kata-tjuta-national-park': { 640: [uluru640Avif, uluru640Webp], 1200: [uluru1200Avif, uluru1200Webp] },
};

/** The header's three prints, `{ key, avif, webp, src }` each, left to right. */
export const challengesHeroPictures = () => CHALLENGES_HERO_SLUGS.map((slug) => printPicture(slug, FILES[slug]));
