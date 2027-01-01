// The print shop's drawing, in the browser (docs/API.md "The print shop"; 11 Dec 2026, the
// user's wish: "mock up our own items by downloading printful base item images and adding
// photos to the design"): the picture as the thing will be seen, laid on Printful's photo of the
// blank product (multiplied, so the paper, the frame's shadow and the mug's shine show through
// it), and the print file Printful prints, made at the picture's own sharpness.
import { SHOP_COLOURS } from '@/utils/constants/brandColours';
import { SHOP_PICTURES } from './shopPictures';
import { MUG_SIDE_SHARE, PRINT_FILE_QUALITY, cropBox, printFileSize, printTarget } from './shopRules';
import { clamp } from '@/utils/functions/numbers';

// A mug's band reaches this share of the way round; its two ends meet at the handle
export const MUG_BAND_SHARE = 0.88;

/** The product photo a variant is drawn on (a framed poster's in its frame's colour) */
export function shopPictureFor(product, variant) {
  if (product?.picture === 'framed') return SHOP_PICTURES[`framed-${variant?.frame ?? 'black'}`];
  return SHOP_PICTURES[product?.picture] ?? null;
}

export function makeCanvas(width, height) {
  const canvas = document.createElement('canvas');
  canvas.width = Math.max(1, Math.round(width));
  canvas.height = Math.max(1, Math.round(height));
  return canvas;
}

/**
 * The edges round a print's front (`face`) filled with the front's own edges mirrored, so a
 * canvas's sides carry on from its front and a postcard's trim is never a white line: left and
 * right beside the front first, then the top and bottom across the whole width (their corners
 * mirrored from the sides). Read from the canvas itself.
 */
export function mirrorEdges(ctx, face, width, height) {
  const canvas = ctx.canvas;
  const flip = (sx, sy, sw, sh, dx, dy, across) => {
    if (sw <= 0 || sh <= 0) return;
    ctx.save();
    if (across) {
      ctx.translate(dx + sw, dy);
      ctx.scale(-1, 1);
    } else {
      ctx.translate(dx, dy + sh);
      ctx.scale(1, -1);
    }
    ctx.drawImage(canvas, sx, sy, sw, sh, 0, 0, sw, sh);
    ctx.restore();
  };
  const left = Math.min(face.x, face.width);
  const right = Math.min(width - face.x - face.width, face.width);
  const top = Math.min(face.y, face.height);
  const bottom = Math.min(height - face.y - face.height, face.height);
  flip(face.x, face.y, left, face.height, face.x - left, face.y, true);
  flip(face.x + face.width - right, face.y, right, face.height, face.x + face.width, face.y, true);
  flip(0, face.y, width, top, 0, face.y - top, false);
  flip(0, face.y + face.height - bottom, width, bottom, 0, face.y + face.height, false);
}

/**
 * The picture's window (`box`) drawn into `width` × `height`: once, filling it (turned a quarter
 * clockwise with `turn`, for a print going into Printful's file on its side), or, for a mug's
 * "on both sides", twice on white, a quarter of the way in from each end. With `face` (its
 * place in these pixels: a canvas's front inside its wrap), the window fills the front and the
 * edges round it are mirrored.
 */
export function drawPrint(ctx, source, box, target, width, height, { turn = false, face = null } = {}) {
  ctx.fillStyle = SHOP_COLOURS.paper;
  ctx.fillRect(0, 0, width, height);
  if (target.copies === 2) {
    const copyWidth = Math.round(width * MUG_SIDE_SHARE);
    for (const middle of [0.25, 0.75]) {
      ctx.drawImage(source, box.sx, box.sy, box.sw, box.sh, Math.round(width * middle - copyWidth / 2), 0, copyWidth, height);
    }
    return;
  }
  const area = face ?? { x: 0, y: 0, width, height };
  if (turn) {
    ctx.save();
    ctx.translate(area.x + area.width, area.y);
    ctx.rotate(Math.PI / 2);
    ctx.drawImage(source, box.sx, box.sy, box.sw, box.sh, 0, 0, area.height, area.width);
    ctx.restore();
  } else {
    ctx.drawImage(source, box.sx, box.sy, box.sw, box.sh, area.x, area.y, area.width, area.height);
  }
  if (face) mirrorEdges(ctx, face, width, height);
}

/**
 * The print as the thing will be seen, at most `maxEdge` on its longer side: a poster's way
 * round, never turned; a mug's whole band. -> a canvas
 */
export function seenPrint(source, product, printFile, { orientation, layout, crop, maxEdge = 1000 }) {
  const target = printTarget(product, printFile, { orientation, layout });
  const box = cropBox({ width: source.width, height: source.height }, target.width / target.height, crop);
  const whole = product.layouts ? printFile : target;
  const scale = maxEdge / Math.max(whole.width, whole.height);
  const canvas = makeCanvas(whole.width * scale, whole.height * scale);
  drawPrint(canvas.getContext('2d'), source, box, target, canvas.width, canvas.height);
  return canvas;
}

// Room round a flat print in the preview, a share of its longer side: its frame and shadow
const FLAT_ROOM = 0.13;

// A flat print laid on its product's photo: the photo turned onto its side for a landscape
// print, and stretched a little so its print's rectangle has the print's shape.
// -> `{ span, crop }`: the print's span, and the part of the photo round the product
function drawFlat(canvas, base, picture, seen) {
  const aspect = seen.width / seen.height;
  let source = base;
  let width = picture.width;
  let height = picture.height;
  let { rect } = picture;
  if (aspect > 1) {
    const turned = makeCanvas(height, width);
    const tc = turned.getContext('2d');
    tc.translate(height, 0);
    tc.rotate(Math.PI / 2);
    tc.drawImage(base, 0, 0, width, height);
    rect = { x: height - rect.y - rect.height, y: rect.x, width: rect.height, height: rect.width };
    source = turned;
    [width, height] = [height, width];
  }
  const stretch = Math.sqrt(aspect / (rect.width / rect.height));
  const fx = stretch;
  const fy = 1 / stretch;
  canvas.width = Math.round(width * fx);
  canvas.height = Math.round(height * fy);
  const ctx = canvas.getContext('2d');
  ctx.drawImage(source, 0, 0, canvas.width, canvas.height);
  ctx.globalCompositeOperation = 'multiply';
  const placed = { x: rect.x * fx, y: rect.y * fy, width: rect.width * fx, height: rect.height * fy };
  ctx.drawImage(seen, placed.x, placed.y, placed.width, placed.height);
  ctx.globalCompositeOperation = 'source-over';
  const room = FLAT_ROOM * Math.max(placed.width, placed.height);
  return {
    span: { x: placed.width, y: placed.height },
    crop: { x: placed.x - room, y: placed.y - room, width: placed.width + 2 * room, height: placed.height + 2 * room },
  };
}

/**
 * Where a column of a mug's photo falls on its band (0 its start, 1 its end), the handle at the
 * photo's left: the side in view is the band's first half, the far side from the handle its middle
 */
export function mugBandAt(x, cylinder) {
  const t = clamp((x - cylinder.cx) / cylinder.r, -1, 1);
  const turn = Math.acos(-t) / (2 * Math.PI);
  return (turn - (1 - MUG_BAND_SHARE) / 2) / MUG_BAND_SHARE;
}

// A mug's band wrapped round the mug in its photo, a column at a time
function drawMug(canvas, base, picture, band) {
  canvas.width = picture.width;
  canvas.height = picture.height;
  const ctx = canvas.getContext('2d');
  ctx.drawImage(base, 0, 0, picture.width, picture.height);
  const { cylinder } = picture;
  ctx.globalCompositeOperation = 'multiply';
  for (let x = Math.ceil(cylinder.cx - cylinder.r); x < Math.floor(cylinder.cx + cylinder.r); x += 1) {
    const from = mugBandAt(x, cylinder);
    const to = mugBandAt(x + 1, cylinder);
    if (to <= 0 || from >= 1) continue;
    const sx = clamp(from, 0, 1) * band.width;
    const sw = Math.max(clamp(to, 0, 1) * band.width - sx, 0.5);
    ctx.drawImage(band, sx, 0, sw, band.height, x, cylinder.top, 1, cylinder.bottom - cylinder.top);
  }
  ctx.globalCompositeOperation = 'source-over';
  const { cx, r, top, bottom } = cylinder;
  return {
    // The side in view is half the band, so the whole band is about twice its width
    span: { x: 4 * r, y: bottom - top },
    // The mug and its handle (about its body's width again to the left), a little room round them
    crop: { x: cx - 2.05 * r, y: top - 0.3 * r, width: 3.3 * r, height: bottom - top + 0.55 * r },
  };
}

/**
 * The preview: the print (`seenPrint`'s) on the product's photo (`base`, its loaded image), on the
 * shop's paper; with `clear`, on nothing (a photo with nothing round the product, the shop adverts'
 * on their navy: utils/shop/shopCutouts.js).
 * -> `{ x, y }`: how many of the canvas's pixels the whole print spans across and down
 */
export function drawProductPreview(canvas, base, picture, seen, { clear = false } = {}) {
  const full = makeCanvas(1, 1);
  const { span, crop } = picture.cylinder ? drawMug(full, base, picture, seen) : drawFlat(full, base, picture, seen);
  // Only the product and a little room round it (Printful's photos are mostly white)
  const x = clamp(Math.round(crop.x), 0, full.width - 1);
  const y = clamp(Math.round(crop.y), 0, full.height - 1);
  canvas.width = Math.max(1, Math.min(full.width - x, Math.round(crop.width)));
  canvas.height = Math.max(1, Math.min(full.height - y, Math.round(crop.height)));
  const ctx = canvas.getContext('2d');
  if (!clear) {
    ctx.fillStyle = SHOP_COLOURS.paper;
    ctx.fillRect(0, 0, canvas.width, canvas.height);
  }
  ctx.drawImage(full, x, y, canvas.width, canvas.height, 0, 0, canvas.width, canvas.height);
  full.width = 0;
  full.height = 0;
  return span;
}

/** A product's photo, loaded. -> an <img> */
export function loadPicture(url) {
  return new Promise((resolve, reject) => {
    const image = new Image();
    image.decoding = 'async';
    image.onload = () => resolve(image);
    image.onerror = () => reject(new Error('The product’s picture couldn’t be loaded.'));
    image.src = url;
  });
}

// Each picture loaded once a visit (a failure is tried again next time)
const loadedPictures = new Map();
/** A product's photo (or the shop's sample), loaded once. -> an <img> */
export function productPicture(url) {
  if (!loadedPictures.has(url)) {
    loadedPictures.set(
      url,
      loadPicture(url).catch((err) => {
        loadedPictures.delete(url);
        throw err;
      }),
    );
  }
  return loadedPictures.get(url);
}

const toBlob = (canvas, type, quality) => new Promise((resolve) => canvas.toBlob(resolve, type, quality));

/**
 * The file Printful prints: its print file's shape, as sharp as the picture allows (never
 * enlarged, never past a browser's canvas), turned into it where the print is, as a JPEG. A
 * canvas's or postcard's front sits in its place in the file, the edges round it mirrored.
 * -> `{ blob, width, height, contentType }`
 */
export async function makePrintFile(source, product, printFile, { orientation, layout, crop }) {
  const target = printTarget(product, printFile, { orientation, layout });
  const box = cropBox({ width: source.width, height: source.height }, target.width / target.height, crop);
  const size = printFileSize(printFile, target, box);
  const canvas = makeCanvas(size.width, size.height);
  const ctx = canvas.getContext('2d');
  ctx.imageSmoothingQuality = 'high';
  const scale = size.width / printFile.width;
  const face = target.face
    ? {
        x: Math.round(target.face.x * scale),
        y: Math.round(target.face.y * scale),
        width: Math.round(target.face.width * scale),
        height: Math.round(target.face.height * scale),
      }
    : null;
  drawPrint(ctx, source, box, target, size.width, size.height, { turn: target.turned, face });
  const blob = await toBlob(canvas, 'image/jpeg', PRINT_FILE_QUALITY);
  canvas.width = 0;
  canvas.height = 0;
  if (!blob) throw new Error('Your photo couldn’t be made into a print file. Please try again.');
  return { blob, width: size.width, height: size.height, contentType: 'image/jpeg' };
}
