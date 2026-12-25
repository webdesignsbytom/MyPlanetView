// The print shop's rules in the browser (docs/API.md "The print shop", JOBS.md job 20): the
// server's limits (copied; a test compares them), how sharp a picture prints at each size, the
// part of it a print shows, and the print file's size. Pure, so tested on their own.
import { currencyOf, formatPrice } from '../constants/plans';
import { SHOP_ADDRESS_LIMITS } from './shopAddresses';
import { SHOP_PRODUCTS } from './shopProducts';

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

// An edge counts past a few pixels: a poster's file may be a pixel off its size
const EDGE_MIN_PX = 4;

/**
 * Printful's print file with the part that's the thing's front (`face`: x, y, width, height in
 * the file's pixels) when the file is bigger than its variant: a canvas's holds the picture's
 * wrap round the sides, a postcard's a trim edge (11 Dec 2026: Printful's 8″ × 10″ canvas file
 * is 11″ × 13″). The variant's own size sits in the middle, the file's way round; the edges
 * are the picture's own edges mirrored (shopDrawing.js). A mug's band, and a file no bigger
 * than its variant, is all front (`face: null`).
 */
export function withFace(product, variant, printFile) {
  if (!printFile) return printFile;
  if (product?.layouts || !variant?.widthCm || !variant?.heightCm) return { ...printFile, face: null };
  const dpi = printFile.dpi || 300;
  const inPixels = (centimetres) => Math.round((centimetres / 2.54) * dpi);
  const long = inPixels(Math.max(variant.widthCm, variant.heightCm));
  const short = inPixels(Math.min(variant.widthCm, variant.heightCm));
  const wide = printFile.width >= printFile.height;
  const width = Math.min(printFile.width, wide ? long : short);
  const height = Math.min(printFile.height, wide ? short : long);
  if (printFile.width - width < EDGE_MIN_PX && printFile.height - height < EDGE_MIN_PX) return { ...printFile, face: null };
  return { ...printFile, face: { x: Math.round((printFile.width - width) / 2), y: Math.round((printFile.height - height) / 2), width, height } };
}

/** The catalogue as the shop's pages use it: each variant's print file with its front (withFace) */
export function prepareCatalogue(catalogue) {
  if (!catalogue?.products) return catalogue;
  return {
    ...catalogue,
    products: catalogue.products.map((entry) => {
      const product = SHOP_PRODUCTS.find((p) => p.key === entry.key) ?? null;
      return {
        ...entry,
        variants: (entry.variants ?? []).map((priced) => {
          const variant = product?.variants.find((v) => v.id === priced.id) ?? null;
          return { ...priced, printFile: withFace(product, variant, priced.printFile) };
        }),
      };
    }),
  };
}

/** Can this product's print go either way round? (A square print and a mug can't.) */
export const canTurn = (product, printFile) => {
  const shape = printFile.face ?? printFile;
  return Boolean(product?.turns) && shape.width !== shape.height;
};

/**
 * The shape the picture is cut to, as the thing will be seen (`width`, `height` in the print
 * file's pixels: its front's), how many copies it holds, whether it's turned into the file (a
 * landscape poster's picture goes into Printful's upright file on its side), and the front's
 * place in the file (`face`, or null when the front is the whole file).
 */
export function printTarget(product, printFile, { orientation = 'portrait', layout = null } = {}) {
  if (product?.layouts) {
    if (layout === 'twice') return { width: Math.round(printFile.width * MUG_SIDE_SHARE), height: printFile.height, turned: false, copies: 2, face: null };
    return { width: printFile.width, height: printFile.height, turned: false, copies: 1, face: null };
  }
  const face = printFile.face ?? null;
  const shape = face ?? printFile;
  if (!canTurn(product, printFile)) return { width: shape.width, height: shape.height, turned: false, copies: 1, face };
  const long = Math.max(shape.width, shape.height);
  const short = Math.min(shape.width, shape.height);
  const width = orientation === 'landscape' ? long : short;
  return { width, height: width === long ? short : long, turned: width !== shape.width, copies: 1, face };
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
 * A size is offered only when it isn't 'poor'. (The print file is withFace's: the front's
 * pixels count, never a canvas's wrap.)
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

/** A price in the shop's money, as formatPrice writes every price: "£12.99", "$16.00"; another currency "12.00 NZD" */
export function formatPence(pence, currency = 'gbp') {
  const code = String(currency || 'gbp').toUpperCase();
  return currencyOf(code) ? formatPrice(pence, code) : `${((Number(pence) || 0) / 100).toFixed(2)} ${code}`;
}

/** Can this variant be ordered? Not once Printful has stopped giving its price (the server's catalogue) */
export const isAvailable = (priced) => priced?.available !== false;

/** The lowest price of a product in the catalogue, for "From £8.99" */
export function fromPrice(catalogueProduct) {
  const prices = (catalogueProduct?.variants ?? []).filter(isAvailable).map((variant) => variant.pricePence).filter(Number.isFinite);
  return prices.length ? Math.min(...prices) : null;
}

/** A buyer's own short name for an order (the server's shopReference) */
export const shopReference = (id) => `SO-${String(id).replace(/-/g, '').slice(0, 8).toUpperCase()}`;
