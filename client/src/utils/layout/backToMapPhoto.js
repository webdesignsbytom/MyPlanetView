// The closing banners' picture (components/common/CallToAction.jsx; 20 Dec 2026, the user's wish: "use
// a image of a map"): on the right of every page's banner back to the map (About, the FAQ, the
// country guides and their index, the month pages, the daily landmark, a trip's page). Since 21 Dec
// 2026 (the user's wish) the site's own world map in the starry night style, each country named in
// its own language: a screenshot of the map page, ours, so no credit line (src/assets/backToMap/CREDITS.txt; the credits
// page lists it). A plain file built into the site, never fetched from the bucket.
import map960Avif from '@/assets/backToMap/world-map-960.avif';
import map960Webp from '@/assets/backToMap/world-map-960.webp';
import map1600Avif from '@/assets/backToMap/world-map-1600.avif';
import map1600Webp from '@/assets/backToMap/world-map-1600.webp';
import { OUR_LICENCE } from '@/utils/challenges/challengePictures';
import { CompanyName } from '@/utils/constants/constants';
import { printPicture } from '@/utils/layout/heroPrints';

export const BACK_TO_MAP_PHOTO = Object.freeze({
  files: { 960: [map960Avif, map960Webp], 1600: [map1600Avif, map1600Webp] },
  title: 'The world on My Planet View in the starry night style, each country in its own language',
  author: CompanyName,
  licence: OUR_LICENCE,
  ours: true,
});

/**
 * The banners' picture, `{ key, avif, webp, src, position }`. A part narrower than the map keeps
 * its middle, Europe and Africa (`position`, the picture's object-position).
 */
export const backToMapPicture = () => ({ ...printPicture('world-map', BACK_TO_MAP_PHOTO.files), position: '50% 50%' });
