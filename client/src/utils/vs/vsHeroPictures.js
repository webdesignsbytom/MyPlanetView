// Vs mode's top (19 Dec 2026, the user's wish: "like the bucket list page, but with text in the
// center and a image either side of travellers having fun somewhere beautiful"; four prints since 21
// Dec 2026, the user's wish: "make it 4 images in both"), plain files built into the site with the
// page, never fetched from the bucket, named for what they show (the same day, the user's wish:
// "rename all the images something good for seo"). CC0, the Pixabay Content License and the
// Unsplash License, none asking for a credit, so the page needs no credit line
// (src/assets/vs/CREDITS.txt; a test checks the licences, and the credits page lists them). Cut to
// 3:2 and saved as AVIF (4:2:0) and WebP.
import ridge640Avif from '@/assets/vs/friends-laughing-mountain-ridge-640.avif';
import ridge640Webp from '@/assets/vs/friends-laughing-mountain-ridge-640.webp';
import ridge1200Avif from '@/assets/vs/friends-laughing-mountain-ridge-1200.avif';
import ridge1200Webp from '@/assets/vs/friends-laughing-mountain-ridge-1200.webp';
import jumping640Avif from '@/assets/vs/friends-jumping-at-sunset-640.avif';
import jumping640Webp from '@/assets/vs/friends-jumping-at-sunset-640.webp';
import jumping1200Avif from '@/assets/vs/friends-jumping-at-sunset-1200.avif';
import jumping1200Webp from '@/assets/vs/friends-jumping-at-sunset-1200.webp';
import trophies640Avif from '@/assets/vs/trophies-and-medals-640.avif';
import trophies640Webp from '@/assets/vs/trophies-and-medals-640.webp';
import trophies1200Avif from '@/assets/vs/trophies-and-medals-1200.avif';
import trophies1200Webp from '@/assets/vs/trophies-and-medals-1200.webp';
import street640Avif from '@/assets/vs/friends-dancing-in-the-street-640.avif';
import street640Webp from '@/assets/vs/friends-dancing-in-the-street-640.webp';
import street1200Avif from '@/assets/vs/friends-dancing-in-the-street-1200.avif';
import street1200Webp from '@/assets/vs/friends-dancing-in-the-street-1200.webp';
import peak640Avif from '@/assets/vs/hikers-climbing-mountain-peak-640.avif';
import peak640Webp from '@/assets/vs/hikers-climbing-mountain-peak-640.webp';
import peak1200Avif from '@/assets/vs/hikers-climbing-mountain-peak-1200.avif';
import peak1200Webp from '@/assets/vs/hikers-climbing-mountain-peak-1200.webp';
import selfie640Avif from '@/assets/vs/friends-group-selfie-640.avif';
import selfie640Webp from '@/assets/vs/friends-group-selfie-640.webp';
import selfie1200Avif from '@/assets/vs/friends-group-selfie-1200.avif';
import selfie1200Webp from '@/assets/vs/friends-group-selfie-1200.webp';
import hiking640Avif from '@/assets/vs/friends-hiking-together-640.avif';
import hiking640Webp from '@/assets/vs/friends-hiking-together-640.webp';
import hiking1200Avif from '@/assets/vs/friends-hiking-together-1200.avif';
import hiking1200Webp from '@/assets/vs/friends-hiking-together-1200.webp';
import lake640Avif from '@/assets/vs/friends-dancing-lake-sunset-640.avif';
import lake640Webp from '@/assets/vs/friends-dancing-lake-sunset-640.webp';
import lake1200Avif from '@/assets/vs/friends-dancing-lake-sunset-1200.avif';
import lake1200Webp from '@/assets/vs/friends-dancing-lake-sunset-1200.webp';
import { printPicture } from '@/utils/layout/heroPrints';

/**
 * The four prints, the left side's two from the top, then the right side's, each with what the
 * credits page says of it. The trophies in the medals' place (21 Dec 2026, the user's wish).
 */
export const VS_HERO_PHOTOS = Object.freeze({
  'friends-laughing-mountain-ridge': {
    files: { 640: [ridge640Avif, ridge640Webp], 1200: [ridge1200Avif, ridge1200Webp] },
    title: 'Men laughing by a green valley',
    author: 'Matheus Ferrero',
    licence: 'CC0',
    source: 'https://commons.wikimedia.org/wiki/File:Men_laughing_by_green_valley_(Unsplash).jpg',
  },
  // The user's Pixabay download, already 3:2, whole
  'friends-jumping-at-sunset': {
    files: { 640: [jumping640Avif, jumping640Webp], 1200: [jumping1200Avif, jumping1200Webp] },
    title: 'Friends jumping for joy at sunset',
    author: 'geralt',
    licence: 'Pixabay Content License',
    source: 'https://pixabay.com/photos/people-3509144/',
  },
  // The user's Unsplash download, 7919 × 5282, whole
  'trophies-and-medals': {
    files: { 640: [trophies640Avif, trophies640Webp], 1200: [trophies1200Avif, trophies1200Webp] },
    title: 'Trophies and medals',
    author: 'Mick Haupt',
    licence: 'Unsplash License',
    source: 'https://unsplash.com/photos/6FZ3kl_ppBM',
  },
  // The user's Pixabay download, already 3:2, whole
  'friends-dancing-in-the-street': {
    files: { 640: [street640Avif, street640Webp], 1200: [street1200Avif, street1200Webp] },
    title: 'Friends dancing in the street',
    author: 'surprising_media',
    licence: 'Pixabay Content License',
    source: 'https://pixabay.com/photos/snapshot-9635223/',
  },
});

/** The top's four prints, the left side's two then the right side's, each `{ key, avif, webp, src }`. */
export const vsHeroPictures = () => Object.entries(VS_HERO_PHOTOS).map(([key, photo]) => printPicture(key, photo.files));

/**
 * A comparison's own page (VsDetail; 21 Dec 2026): four photos of its own, as no page's photo is
 * used on another (the user, the same day: "you cant use these images we already use them on
 * pages"). On the left hikers racing up a rocky ridge over friends taking a group selfie, on the
 * right friends walking a trail together over friends dancing by a lake at sunset: the first two
 * CC0 from Wikimedia Commons, whole (each 3:2), from a 1920 px copy; the selfie and the lake the
 * user's Unsplash downloads (3800 × 2138 and 3840 × 2160), cut to 3:2 from the middle.
 */
export const VS_GROUP_HERO_PHOTOS = Object.freeze({
  'hikers-climbing-mountain-peak': {
    files: { 640: [peak640Avif, peak640Webp], 1200: [peak1200Avif, peak1200Webp] },
    title: 'Hikers climbing to a peak',
    author: 'Mathias Jensen',
    licence: 'CC0',
    source: 'https://commons.wikimedia.org/wiki/File:Hikers_at_peak_(Unsplash).jpg',
  },
  'friends-group-selfie': {
    files: { 640: [selfie640Avif, selfie640Webp], 1200: [selfie1200Avif, selfie1200Webp] },
    title: 'Friends taking a group selfie',
    author: 'Vitaly Gariev',
    licence: 'Unsplash License',
    source: 'https://unsplash.com/photos/FFbz6BIRCV0',
  },
  'friends-hiking-together': {
    files: { 640: [hiking640Avif, hiking640Webp], 1200: [hiking1200Avif, hiking1200Webp] },
    title: 'A group of friends on a hike',
    author: 'Altitonantis',
    licence: 'CC0',
    source: 'https://commons.wikimedia.org/wiki/File:A_group_of_friends_on_a_casual_hike.jpg',
  },
  'friends-dancing-lake-sunset': {
    files: { 640: [lake640Avif, lake640Webp], 1200: [lake1200Avif, lake1200Webp] },
    title: 'Friends dancing by a lake at sunset',
    author: 'Vitaly Gariev',
    licence: 'Unsplash License',
    source: 'https://unsplash.com/photos/iqr2NaFrCKE',
  },
});

/** A comparison's page's four prints, the left side's two then the right side's, each `{ key, avif, webp, src }`. */
export const vsGroupHeroPictures = () => Object.entries(VS_GROUP_HERO_PHOTOS).map(([key, photo]) => printPicture(key, photo.files));
