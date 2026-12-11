// The print shop's rules in the browser (docs/API.md "The print shop", JOBS.md job 20): the
// server's limits (copied; a test compares them), how sharp a picture prints at each size, the
// part of it a print shows, and the print file's size. Pure, so tested on their own.
import { SHOP_ADDRESS_LIMITS } from './shopAddresses';

const MB = 1024 * 1024;

// The server's (src/utils/shop.js)
export const SHOP_QUANTITY_MAX = 50;
export const PRINT_FILE_TYPES = Object.freeze(['image/jpeg', 'image/png']);
export const PRINT_FILE_MAX_BYTES = 60 * MB;
export const GIFT_NOTE_MAX = SHOP_ADDRESS_LIMITS.giftNote;
export const SHOP_CLAIMS_DAYS = 60;

// How sharp a picture prints (the user's wish, 11 Dec 2026: "let them know if the images are low
// dpi", and "limit the products available ... so they dont get something bad"): Printful asks
// for 150 dots an inch; from 100 it's offered with a warning that it may look soft up close,
// and below 100 that size isn't offered at all.
export const GOOD_DPI = 150;
export const MIN_DPI = 100;

// A mug's picture "on both sides": two copies, each this share of the band's width, centred a
// quarter of the way in from each end (the band's ends meet at the handle)
export const MUG_SIDE_SHARE = 0.42;

// The print file is never bigger than the picture can fill (no enlarging: Printful scales it
// to the product) nor than a phone's browser can draw (Safari's canvas stops at about 16.7
// million pixels)
export const PRINT_FILE_MAX_PIXELS = 16_000_000;
export const PRINT_FILE_QUALITY = 0.92;

const clamp = (value, min, max) => Math.min(max, Math.max(min, value));

/** A picture's own way round: landscape when wider than tall, else portrait */
export const pictureOrientation = (picture) => (picture && picture.width > picture.height ? 'landscape' : 'portrait');

/** Can this product's print go either way round? (A square print and a mug can't.) */
export const canTurn = (product, printFile) => Boolean(product?.turns) && printFile.width !== printFile.height;

/**
 * The shape the picture is cut to, as the thing will be seen (`width`, `height` in the print
 * file's pixels), how many copies it holds, and whether it's turned into the file: a landscape
 * poster's picture goes into Printful's upright file on its side.
 */
export function printTarget(product, printFile, { orientation = 'portrait', layout = null } = {}) {
  if (product?.layouts) {
    if (layout === 'twice') return { width: Math.round(printFile.width * MUG_SIDE_SHARE), height: printFile.height, turned: false, copies: 2 };
    return { width: printFile.width, height: printFile.height, turned: false, copies: 1 };
  }
  if (!canTurn(product, printFile)) return { width: printFile.width, height: printFile.height, turned: false, copies: 1 };
  const long = Math.max(printFile.width, printFile.height);
  const short = Math.min(printFile.width, printFile.height);
  const width = orientation === 'landscape' ? long : short;
  return { width, height: width === long ? short : long, turned: width !== printFile.width, copies: 1 };
}

/** A fresh crop: the middle of the picture, as much of it as fits */
export const FULL_CROP = Object.freeze({ x: 0.5, y: 0.5, zoom: 1 });
export const MAX_ZOOM = 4;

/**
 * The part of the picture a print shows (`sx`, `sy`, `sw`, `sh` in the picture's pixels): the
 * biggest window of the print's shape, made smaller by `zoom` and moved to `x`, `y` (its middle,
 * as a share of the picture's width and height), never past the picture's edges.
 */
export function cropBox(picture, aspect, crop = FULL_CROP) {
  const zoom = clamp(Number(crop?.zoom) || 1, 1, MAX_ZOOM);
  let sw = picture.width;
  let sh = picture.width / aspect;
  if (sh > picture.height) {
    sh = picture.height;
    sw = picture.height * aspect;
  }
  sw /= zoom;
  sh /= zoom;
  const sx = clamp((crop?.x ?? 0.5) * picture.width - sw / 2, 0, picture.width - sw);
  const sy = clamp((crop?.y ?? 0.5) * picture.height - sh / 2, 0, picture.height - sh);
  return { sx, sy, sw, sh };
}

/** A crop moved by a share of the picture, kept where its window stays inside the picture */
export function moveCrop(picture, aspect, crop, dx, dy) {
  const box = cropBox(picture, aspect, crop);
  const x = clamp(crop.x + dx, box.sw / 2 / picture.width, 1 - box.sw / 2 / picture.width);
  const y = clamp(crop.y + dy, box.sh / 2 / picture.height, 1 - box.sh / 2 / picture.height);
  return { ...crop, x, y };
}

/** How many of the picture's pixels an inch of the print gets */
export function printDpi(box, target, fileDpi = 300) {
  // Divided last, so a picture of exactly 150 dpi reads as 150, never 149.99…
  return target.width > 0 ? (box.sw * (fileDpi || 300)) / target.width : 0;
}

/** 'good', 'soft' (offered, with a warning) or 'poor' (not offered) */
export const dpiQuality = (dpi) => (dpi >= GOOD_DPI ? 'good' : dpi >= MIN_DPI ? 'soft' : 'poor');

/**
 * How well a picture suits one variant, the whole picture used (no zoom): `{ dpi, quality }`.
 * A size is offered only when it isn't 'poor'.
 */
export function variantFit(product, printFile, picture, { orientation, layout } = {}) {
  const target = printTarget(product, printFile, { orientation, layout });
  const box = cropBox(picture, target.width / target.height, FULL_CROP);
  const dpi = printDpi(box, target, printFile.dpi);
  return { dpi, quality: dpiQuality(dpi) };
}

/**
 * The print file's size in pixels: Printful's, made smaller where the picture's window has fewer
 * pixels than its place (never enlarged) or a browser couldn't draw it; the same shape always.
 */
export function printFileSize(printFile, target, box, maxPixels = PRINT_FILE_MAX_PIXELS) {
  const scale = Math.min(1, box.sw / target.width, Math.sqrt(maxPixels / (printFile.width * printFile.height)));
  return { width: Math.max(1, Math.round(printFile.width * scale)), height: Math.max(1, Math.round(printFile.height * scale)) };
}

/** A price in the shop's money: "£12.99" */
export function formatPence(pence, currency = 'gbp') {
  const code = String(currency || 'gbp').toUpperCase();
  try {
    return new Intl.NumberFormat('en-GB', { style: 'currency', currency: code }).format(pence / 100);
  } catch {
    return `${(pence / 100).toFixed(2)} ${code}`;
  }
}

/** The lowest price of a product in the catalogue, for "From £8.99" */
export function fromPrice(catalogueProduct) {
  const prices = (catalogueProduct?.variants ?? []).map((variant) => variant.pricePence).filter(Number.isFinite);
  return prices.length ? Math.min(...prices) : null;
}

/** A buyer's own short name for an order (the server's shopReference) */
export const shopReference = (id) => `SO-${String(id).replace(/-/g, '').slice(0, 8).toUpperCase()}`;
