// The home page's row of four travel photos (components/home/HomeTravelRow.jsx; 24 Dec 2026, the
// user's wish: "a row of 4 images just like this from the challenges page"), each at its own width
// as an AVIF and a WebP (images/src/tools/home-row-photos.mjs), in utils/home/destinations.js'
// HOME_ROW_PHOTOS order: Cuernos del Paine, Hawa Mahal, Uluru and the Mamanuca Islands.
import paine600Avif from '@/assets/home/row/152-600.avif';
import paine600Webp from '@/assets/home/row/152-600.webp';
import hawaMahal573Avif from '@/assets/home/row/356-573.avif';
import hawaMahal573Webp from '@/assets/home/row/356-573.webp';
import uluru573Avif from '@/assets/home/row/036-573.avif';
import uluru573Webp from '@/assets/home/row/036-573.webp';
import mamanuca600Avif from '@/assets/home/row/242-600.avif';
import mamanuca600Webp from '@/assets/home/row/242-600.webp';
import { printPicture } from '@/utils/layout/heroPrints';
import { HOME_ROW_PHOTOS } from './destinations';

const FILES = {
  152: { 600: [paine600Avif, paine600Webp] },
  356: { 573: [hawaMahal573Avif, hawaMahal573Webp] },
  '036': { 573: [uluru573Avif, uluru573Webp] },
  242: { 600: [mamanuca600Avif, mamanuca600Webp] },
};

/** The row's four pictures, left to right, each utils/layout/heroPrints.js `printPicture`. */
export const homeRowPictures = () => HOME_ROW_PHOTOS.map((id) => printPicture(id, FILES[id]));
