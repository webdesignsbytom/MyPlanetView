// The home page's pictures of the site (21 Dec 2026, the user's wish: "lots of images to show off
// features easily to people"): screenshots, each 3:2, made by images/src/tools/home-pictures.mjs
// (homeShotFiles.js, generated). Stand-ins for now: mock mode's demo map, until the showcase
// account's photos (docs/design/SITE-PICTURES.md). The page is eager, so only their addresses
// are in its code. Pure.
import { HOME_SHOT_FILES } from './homeShotFiles';
import { printPicture } from '@/utils/layout/heroPrints';

/** Every picture there is, by its key. */
export const HOME_SHOT_KEYS = Object.freeze(Object.keys(HOME_SHOT_FILES));

/** One picture as a print's srcsets (heroPrints.js printPicture): `{ key, avif, webp, src }`. Null for a key it hasn't. */
export function homeShot(key) {
  const files = HOME_SHOT_FILES[key];
  return files ? printPicture(key, files) : null;
}
