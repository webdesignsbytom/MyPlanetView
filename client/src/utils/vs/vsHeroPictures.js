// Vs mode's top (19 Dec 2026, the user's wish: "like the bucket list page, but with text in the
// center and a image either side of travellers having fun somewhere beautiful"): two photos of
// friends travelling, plain files built into the site with the page, never fetched from the
// bucket. Both CC0, so the page needs no credit line (src/assets/vs/CREDITS.txt; a test checks the
// licences, and the credits page lists them). Cut to 3:2 and saved as AVIF (4:2:0) and WebP.
import ridge640Avif from '@/assets/vs/friends-ridge-640.avif';
import ridge640Webp from '@/assets/vs/friends-ridge-640.webp';
import ridge1200Avif from '@/assets/vs/friends-ridge-1200.avif';
import ridge1200Webp from '@/assets/vs/friends-ridge-1200.webp';
import sunset640Avif from '@/assets/vs/friends-sunset-640.avif';
import sunset640Webp from '@/assets/vs/friends-sunset-640.webp';
import sunset1200Avif from '@/assets/vs/friends-sunset-1200.avif';
import sunset1200Webp from '@/assets/vs/friends-sunset-1200.webp';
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
  'friends-sunset': {
    files: { 640: [sunset640Avif, sunset640Webp], 1200: [sunset1200Avif, sunset1200Webp] },
    title: 'Orange sunset celebration',
    author: 'Levi Guzman',
    licence: 'CC0',
    source: 'https://commons.wikimedia.org/wiki/File:Orange_sunset_celebration_(Unsplash).jpg',
  },
});

/** The top's two prints, left then right, each `{ key, avif, webp, src }`. */
export const vsHeroPictures = () => Object.entries(VS_HERO_PHOTOS).map(([key, photo]) => printPicture(key, photo.files));
