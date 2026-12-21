// The daily landmark's top (21 Dec 2026, the user's wish: "a hero similar to" Vs mode's "but with 3
// smaller images on each side of the text. with pictures of landmarks in them"): six landmark
// photos on prints, three either side of the words, plain files built into the site with the page,
// never fetched from the bucket, cut from their postcard copies (assets/media/postcardPhotos/,
// already 3:2) and saved as AVIF (4:2:0) and WebP at 480 and 800 wide (src/assets/daily/CREDITS.txt).
// All public domain or CC0, so the page needs no credit line (a test checks the licences, and the credits page lists them;
// utils/map/landmarkPhotos.js holds each one's author and licence), and none shown on another
// page's top or band. Pure.
import westminster480Avif from '@/assets/daily/westminster-palace-and-abbey-480.avif';
import westminster480Webp from '@/assets/daily/westminster-palace-and-abbey-480.webp';
import westminster800Avif from '@/assets/daily/westminster-palace-and-abbey-800.avif';
import westminster800Webp from '@/assets/daily/westminster-palace-and-abbey-800.webp';
import greatWall480Avif from '@/assets/daily/great-wall-of-china-badaling-480.avif';
import greatWall480Webp from '@/assets/daily/great-wall-of-china-badaling-480.webp';
import greatWall800Avif from '@/assets/daily/great-wall-of-china-badaling-800.avif';
import greatWall800Webp from '@/assets/daily/great-wall-of-china-badaling-800.webp';
import humayun480Avif from '@/assets/daily/humayun-s-tomb-480.avif';
import humayun480Webp from '@/assets/daily/humayun-s-tomb-480.webp';
import humayun800Avif from '@/assets/daily/humayun-s-tomb-800.avif';
import humayun800Webp from '@/assets/daily/humayun-s-tomb-800.webp';
import alhambra480Avif from '@/assets/daily/alhambra-480.avif';
import alhambra480Webp from '@/assets/daily/alhambra-480.webp';
import alhambra800Avif from '@/assets/daily/alhambra-800.avif';
import alhambra800Webp from '@/assets/daily/alhambra-800.webp';
import uluru480Avif from '@/assets/daily/uluru-kata-tjuta-national-park-480.avif';
import uluru480Webp from '@/assets/daily/uluru-kata-tjuta-national-park-480.webp';
import uluru800Avif from '@/assets/daily/uluru-kata-tjuta-national-park-800.avif';
import uluru800Webp from '@/assets/daily/uluru-kata-tjuta-national-park-800.webp';
import citadelle480Avif from '@/assets/daily/citadelle-laferriere-480.avif';
import citadelle480Webp from '@/assets/daily/citadelle-laferriere-480.webp';
import citadelle800Avif from '@/assets/daily/citadelle-laferriere-800.avif';
import citadelle800Webp from '@/assets/daily/citadelle-laferriere-800.webp';
import { printPicture } from '@/utils/layout/heroPrints';

/**
 * The six prints' landmarks, the left side's three from the top, then the right side's: Big Ben
 * and Westminster, the Great Wall at Badaling and Humayun's Tomb; the Alhambra, Uluru and the
 * Citadelle Laferrière. A spread of the world, Europe, Asia, Oceania and the Americas.
 */
export const DAILY_HERO_SLUGS = Object.freeze([
  'westminster-palace-and-abbey',
  'great-wall-of-china-badaling',
  'humayun-s-tomb',
  'alhambra',
  'uluru-kata-tjuta-national-park',
  'citadelle-laferriere',
]);

const FILES = {
  'westminster-palace-and-abbey': { 480: [westminster480Avif, westminster480Webp], 800: [westminster800Avif, westminster800Webp] },
  'great-wall-of-china-badaling': { 480: [greatWall480Avif, greatWall480Webp], 800: [greatWall800Avif, greatWall800Webp] },
  'humayun-s-tomb': { 480: [humayun480Avif, humayun480Webp], 800: [humayun800Avif, humayun800Webp] },
  alhambra: { 480: [alhambra480Avif, alhambra480Webp], 800: [alhambra800Avif, alhambra800Webp] },
  'uluru-kata-tjuta-national-park': { 480: [uluru480Avif, uluru480Webp], 800: [uluru800Avif, uluru800Webp] },
  'citadelle-laferriere': { 480: [citadelle480Avif, citadelle480Webp], 800: [citadelle800Avif, citadelle800Webp] },
};

/** Each print's `{ key, avif, webp, src }` (`key` its landmark's slug), the left side's three first. */
export const dailyHeroPictures = () => DAILY_HERO_SLUGS.map((slug) => printPicture(slug, FILES[slug]));

/** The top's words: the kicker, the title and the lines under it (the title card's subtitle until 21 Dec 2026). */
export const DAILY_HERO_WORDS = Object.freeze({
  kicker: 'My Planet View · Game',
  title: 'The daily landmark',
  lines: ['One landmark a day, drawn as a little 3D model.', 'Guess which country it’s in, in six tries,', 'then share your squares with your friends.'],
});
