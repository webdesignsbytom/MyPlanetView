// The Map Poster’s sizes and its print-ready file (22 Nov 2026, the user’s wish, from the business
// review: "your map as a printed poster: the best fit" of the things to sell): the paper sizes (and
// one of the person’s own), the wallpapers’ screens (10 Dec 2026, job 7), the pixels each takes at
// 300 dpi or the most the browser can draw, and the PNG that says its resolution. The picture itself
// is the ticket (24 Dec 2026, the user’s wish: "ship them to the live side replacing the old ones";
// utils/pictures/ticketPictures.js).
import { pngWithDpi } from './pngDpi';

// Paper sizes, landscape (width × height in millimetres)
export const POSTER_SIZES = Object.freeze([
  { id: 'A4', label: 'A4 (29.7 × 21 cm)', mm: [297, 210] },
  { id: 'A3', label: 'A3 (42 × 29.7 cm)', mm: [420, 297] },
  { id: 'A2', label: 'A2 (59.4 × 42 cm)', mm: [594, 420] },
  { id: '70x50', label: '70 × 50 cm', mm: [700, 500] },
]);
// Screens (10 Dec 2026, job 7): a phone's (the biggest iPhone's, which every other phone
// scales down from) and a computer's (4K, 16:9), in pixels (`px`), with no print resolution
export const WALLPAPER_SIZES = Object.freeze([
  Object.freeze({ id: 'phone', label: 'Phone wallpaper (1,290 × 2,796 pixels)', px: Object.freeze([1290, 2796]), file: 'wallpaper-phone', wallpaper: 'phone' }),
  Object.freeze({ id: 'desktop', label: 'Computer wallpaper (3,840 × 2,160 pixels)', px: Object.freeze([3840, 2160]), file: 'wallpaper-desktop', wallpaper: 'desktop' }),
]);
// A size of the person's own (27 Nov 2026, the user's wish): each side in centimetres, either
// way round (a tall one too), within these
export const CUSTOM_SIZE = 'custom';
export const CUSTOM_CM_MIN = 10;
export const CUSTOM_CM_MAX = 150;

// Print quality; a browser that can't draw a canvas that big (phones' are smaller) gets the
// next that fits (100 dpi only for the biggest custom sizes)
export const PRINT_DPI = 300;
const FALLBACK_DPI = [300, 250, 200, 150, 100];

/** A size, by its id or as a size itself (a custom one): `{ id, label, mm }`, or a wallpaper's `{ id, label, px, wallpaper }`. */
export const posterSize = (size) =>
  size && typeof size === 'object' && (size.mm || size.px)
    ? size
    : (POSTER_SIZES.find((known) => known.id === size) ?? WALLPAPER_SIZES.find((known) => known.id === size) ?? POSTER_SIZES[1]);

/** Whether a size is a screen's (a wallpaper), not a paper's. */
export const isWallpaper = (size) => Boolean(posterSize(size).px);

/** A size's shape, width and height: a paper's millimetres or a screen's pixels. */
export const sizeShape = (size) => posterSize(size).px ?? posterSize(size).mm;

const cmWords = (cm) => cm.toLocaleString('en-GB', { maximumFractionDigits: 1 });

/** A custom size from its sides in centimetres (to a millimetre): "60 × 40 cm". */
export function customSize(widthCm, heightCm) {
  const width = Math.round(widthCm * 10) / 10;
  const height = Math.round(heightCm * 10) / 10;
  return Object.freeze({
    id: CUSTOM_SIZE,
    label: `${cmWords(width)} × ${cmWords(height)} cm`,
    file: `${width}x${height}cm`,
    mm: Object.freeze([Math.round(width * 10), Math.round(height * 10)]),
  });
}

/**
 * The custom size typed in the two boxes (centimetres; a comma for the decimal point too):
 * `{ size }`, or `{ error }` in words when a side is missing, not a number or out of range.
 */
export function parseCustomSize(widthText, heightText) {
  const sides = [widthText, heightText].map((text) => String(text ?? '').trim().replace(',', '.'));
  const [width, height] = sides.map((text) => (/^\d+(\.\d+)?$/.test(text) ? Number(text) : NaN));
  if (!sides[0] || !sides[1]) return { error: 'Type the width and the height in centimetres.' };
  if (!Number.isFinite(width) || !Number.isFinite(height)) return { error: 'The width and the height are numbers of centimetres, such as 60 or 42.5.' };
  if ([width, height].some((cm) => cm < CUSTOM_CM_MIN || cm > CUSTOM_CM_MAX)) {
    return { error: `Each side is ${CUSTOM_CM_MIN} to ${CUSTOM_CM_MAX} cm.` };
  }
  return { size: customSize(width, height) };
}

/** The file name's part for a size: "A3", "60x40cm". */
export const posterFilePart = (size) => posterSize(size).file ?? posterSize(size).id;

/** A paper size's pixels at `dpi` (a wallpaper's own pixels): `{ width, height }`. */
export function posterPixels(size, dpi = PRINT_DPI) {
  const shown = posterSize(size);
  if (shown.px) return { width: shown.px[0], height: shown.px[1] };
  const [w, h] = shown.mm;
  return { width: Math.round((w / 25.4) * dpi), height: Math.round((h / 25.4) * dpi) };
}

/** Can this browser draw (and read back) a canvas this big? */
function canvasFits(width, height) {
  try {
    const canvas = document.createElement('canvas');
    canvas.width = width;
    canvas.height = height;
    const ctx = canvas.getContext('2d');
    if (!ctx) return false;
    ctx.fillRect(width - 1, height - 1, 1, 1);
    const ok = ctx.getImageData(width - 1, height - 1, 1, 1).data[3] !== 0;
    canvas.width = 0;
    canvas.height = 0;
    return ok;
  } catch {
    return false;
  }
}

/** The best this browser can do for a size (an id or a size): `{ width, height, dpi }` (a wallpaper's `dpi` null), or null. */
export function printablePixels(size) {
  if (isWallpaper(size)) {
    const pixels = posterPixels(size);
    return canvasFits(pixels.width, pixels.height) ? { ...pixels, dpi: null } : null;
  }
  for (const dpi of FALLBACK_DPI) {
    const pixels = posterPixels(size, dpi);
    if (canvasFits(pixels.width, pixels.height)) return { ...pixels, dpi };
  }
  return null;
}

/** The canvas as a PNG that says its print resolution (`dpi`; a wallpaper's null: none). */
export async function posterPng(canvas, dpi = PRINT_DPI) {
  const blob = await new Promise((resolve, reject) =>
    canvas.toBlob((made) => (made ? resolve(made) : reject(new Error('The poster couldn’t be made: try a smaller size.'))), 'image/png'),
  );
  if (!dpi) return blob;
  return new Blob([pngWithDpi(new Uint8Array(await blob.arrayBuffer()), dpi)], { type: 'image/png' });
}
