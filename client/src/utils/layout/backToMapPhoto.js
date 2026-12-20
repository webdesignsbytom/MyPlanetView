// The closing banners' photo (components/common/CallToAction.jsx; 20 Dec 2026, the user's wish: "use
// a image of a map"): a compass on an old map, on the right of every page's banner back to the map
// (About, the FAQ, the country guides and their index, the month pages, the daily landmark, a trip's
// page). A plain file built into the site, never fetched from the bucket. CC0, so the banners need no
// credit line (src/assets/backToMap/CREDITS.txt; a test checks the licence, and the credits page lists it).
import compass960Avif from '@/assets/backToMap/compass-map-960.avif';
import compass960Webp from '@/assets/backToMap/compass-map-960.webp';
import compass1600Avif from '@/assets/backToMap/compass-map-1600.avif';
import compass1600Webp from '@/assets/backToMap/compass-map-1600.webp';
import { printPicture } from '@/utils/layout/heroPrints';

export const BACK_TO_MAP_PHOTO = Object.freeze({
  files: { 960: [compass960Avif, compass960Webp], 1600: [compass1600Avif, compass1600Webp] },
  title: 'Top view of a compass on a map',
  author: 'Himesh Kumar Behera',
  licence: 'CC0',
  source: 'https://commons.wikimedia.org/wiki/File:Top_view_of_a_compass_on_a_map_(Unsplash).jpg',
});

/**
 * The banners' photo, `{ key, avif, webp, src, position }`. The compass is on the photo's left, so
 * a part narrower than the photo keeps its left (`position`, the photo's object-position).
 */
export const backToMapPicture = () => ({ ...printPicture('compass-map', BACK_TO_MAP_PHOTO.files), position: '15% 50%' });
