// Vs mode's top (19 Dec 2026, the user's wish: "like the bucket list page, but with text in the
// center and a image either side of travellers having fun somewhere beautiful"): friends on a
// green ridge, and on the right gold, silver and bronze medals (21 Dec 2026, the user's wish, in the
// orange sunset's place, whose files the About page keeps), plain files built into the site with
// the page, never fetched from the bucket. CC0 and the Pexels License, neither asking for a credit,
// so the page needs no credit line (src/assets/vs/CREDITS.txt; a test checks the licences, and the
// credits page lists them). Cut to 3:2 and saved as AVIF (4:2:0) and WebP.
import ridge640Avif from '@/assets/vs/friends-ridge-640.avif';
import ridge640Webp from '@/assets/vs/friends-ridge-640.webp';
import ridge1200Avif from '@/assets/vs/friends-ridge-1200.avif';
import ridge1200Webp from '@/assets/vs/friends-ridge-1200.webp';
import medals640Avif from '@/assets/vs/medals-640.avif';
import medals640Webp from '@/assets/vs/medals-640.webp';
import medals1200Avif from '@/assets/vs/medals-1200.avif';
import medals1200Webp from '@/assets/vs/medals-1200.webp';
import peak640Avif from '@/assets/vs/hikers-peak-640.avif';
import peak640Webp from '@/assets/vs/hikers-peak-640.webp';
import peak1200Avif from '@/assets/vs/hikers-peak-1200.avif';
import peak1200Webp from '@/assets/vs/hikers-peak-1200.webp';
import trail640Avif from '@/assets/vs/friends-trail-640.avif';
import trail640Webp from '@/assets/vs/friends-trail-640.webp';
import trail1200Avif from '@/assets/vs/friends-trail-1200.avif';
import trail1200Webp from '@/assets/vs/friends-trail-1200.webp';
import { printPicture } from '@/utils/layout/heroPrints';

/** The two prints, left then right, each with what the credits page says of it. */
export const VS_HERO_PHOTOS = Object.freeze({
  'friends-ridge': {
    files: { 640: [ridge640Avif, ridge640Webp], 1200: [ridge1200Avif, ridge1200Webp] },
    title: 'Men laughing by a green valley',
    author: 'Matheus Ferrero',
    licence: 'CC0',
    source: 'https://commons.wikimedia.org/wiki/File:Men_laughing_by_green_valley_(Unsplash).jpg',
  },
  // The user's Pexels download, 4714 × 3037, cut to 3:2 from the middle (Pexels' licence doesn't
  // ask to say so)
  medals: {
    files: { 640: [medals640Avif, medals640Webp], 1200: [medals1200Avif, medals1200Webp] },
    title: 'Gold, silver and bronze medals',
    author: 'DS stories',
    licence: 'Pexels License',
    source: 'https://www.pexels.com/photo/7267538/',
  },
});

/** The top's two prints, left then right, each `{ key, avif, webp, src }`. */
export const vsHeroPictures = () => Object.entries(VS_HERO_PHOTOS).map(([key, photo]) => printPicture(key, photo.files));

/**
 * A comparison's own page (VsDetail; 21 Dec 2026): two photos of its own, as no page's photo is
 * used on another (the user, the same day: "you cant use these images we already use them on
 * pages"). Hikers racing up a rocky ridge on the left, friends walking a trail together on the
 * right, both CC0 from Wikimedia Commons, whole (each 3:2), from a 1920 px copy.
 */
export const VS_GROUP_HERO_PHOTOS = Object.freeze({
  'hikers-peak': {
    files: { 640: [peak640Avif, peak640Webp], 1200: [peak1200Avif, peak1200Webp] },
    title: 'Hikers climbing to a peak',
    author: 'Mathias Jensen',
    licence: 'CC0',
    source: 'https://commons.wikimedia.org/wiki/File:Hikers_at_peak_(Unsplash).jpg',
  },
  'friends-trail': {
    files: { 640: [trail640Avif, trail640Webp], 1200: [trail1200Avif, trail1200Webp] },
    title: 'A group of friends on a hike',
    author: 'Altitonantis',
    licence: 'CC0',
    source: 'https://commons.wikimedia.org/wiki/File:A_group_of_friends_on_a_casual_hike.jpg',
  },
});

/** A comparison's page's two prints, left then right, each `{ key, avif, webp, src }`. */
export const vsGroupHeroPictures = () => Object.entries(VS_GROUP_HERO_PHOTOS).map(([key, photo]) => printPicture(key, photo.files));
