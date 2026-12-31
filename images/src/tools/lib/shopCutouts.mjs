// The shop adverts' product photos with nothing round them (images/src/tools/shop-cutouts.mjs): what
// the white is on each of Printful's photos and how it's taken out. Pure, for the tests.

// The photos the shop's adverts draw (each product's first choice: the framed print in black)
export const CUTOUT_NAMES = Object.freeze(['framed-black', 'canvas', 'mug']);
// Light enough to start the white from, at the photo's edge
const EDGE_WHITE = 245;
// Light enough to be the white or a shadow on it
const LIGHTEST_SHADOW = 120;
// The most the white or a shadow changes from one pixel to the next (a frame's shadow on the wall
// darkens 8 a pixel right beside it; the products' own edges are far steeper, or kept: KEEP)
const STEP = 12;

const inEllipse = (x, y, cx, cy, rx, ry) => ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1;
/** Whether (x, y) is inside the outline `points` ([x, y] corners in turn). */
function inPolygon(x, y, points) {
  let inside = false;
  for (let i = 0, j = points.length - 1; i < points.length; j = i++) {
    const [xi, yi] = points[i];
    const [xj, yj] = points[j];
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}

// The mug's handle, measured on the photo row by row and column by column (31 Dec 2026): its
// outside edge, and the hole through it (the white seen through it), from the body round
const HANDLE = Object.freeze([
  [216, 315], [195, 320], [165, 319], [150, 320], [135, 323], [120, 328], [105, 335], [90, 347], [75, 364], [66, 380], [56, 400], [50, 420], [45, 440], [42, 460], [40, 480],
  [40, 500], [41, 520], [42, 540], [45, 560], [48, 580], [54, 600], [62, 620], [75, 642], [90, 662], [105, 675], [120, 684], [135, 690], [150, 694], [165, 695], [195, 694], [216, 695],
]);
const HANDLE_HOLE = Object.freeze([
  [214, 388], [210, 384], [195, 373], [180, 365], [165, 361], [150, 361], [135, 367], [120, 376], [105, 389], [98, 400], [90, 420], [83, 440], [79, 460], [77, 480], [76, 500],
  [77, 520], [79, 540], [83, 560], [89, 580], [97, 600], [105, 615], [120, 632], [135, 643], [150, 648], [165, 648], [180, 645], [195, 639], [210, 627], [214, 624],
]);

// What the white may never take, measured on the photos (31 Dec 2026): a white product's light
// sides and shading run on into its shadow without a step. The canvas: its front and its sides, a
// couple of pixels in from its edges. The mug: its body (the rim's curve over it, the foot's under
// it) and its handle round the hole through it.
export const KEEP = Object.freeze({
  canvas: (x, y) => x >= 126 && x <= 570 && y >= 202 && y <= 797,
  mug: (x, y) => {
    const body = x >= 216 && x <= 598 && (y >= 282 || inEllipse(x, y, 407, 282, 191, 18)) && (y <= 716 || inEllipse(x, y, 407, 716, 191, 39));
    return body || (x < 220 && inPolygon(x, y, HANDLE) && !inPolygon(x, y, HANDLE_HOLE));
  },
});
// White the edges can't reach, started from too: the white seen through the mug's handle
export const HOLES = Object.freeze({ mug: Object.freeze([[150, 490]]) });

/**
 * The see-through copy of a photo's pixels (`data`, RGBA, `width` × `height`), in place: the white
 * and the shadows on it found from the edges inwards (and from `holes`, `[x, y]` points), never
 * into what `keep(x, y)` says is the product, each turned from white to see-through (a pixel's
 * darkest channel says how much of it isn't the white: none is clear, a grey shadow a see-through
 * black). Pure, for the tests. -> `{ data, cleared }`, how many pixels it took.
 */
export function clearWhite(data, width, height, { keep = null, holes = [] } = {}) {
  const count = width * height;
  const light = new Uint8Array(count);
  for (let i = 0; i < count; i++) light[i] = Math.min(data[i * 4], data[i * 4 + 1], data[i * 4 + 2]);
  const white = new Uint8Array(count);
  if (keep) {
    // The product's own pixels marked as never the white (2: kept)
    for (let i = 0; i < count; i++) if (keep(i % width, Math.floor(i / width))) white[i] = 2;
  }
  const queue = new Int32Array(count);
  let head = 0;
  let tail = 0;
  const take = (i) => {
    white[i] = 1;
    queue[tail++] = i;
  };
  for (let x = 0; x < width; x++) {
    for (const i of [x, (height - 1) * width + x]) if (!white[i] && light[i] >= EDGE_WHITE) take(i);
  }
  for (let y = 0; y < height; y++) {
    for (const i of [y * width, y * width + width - 1]) if (!white[i] && light[i] >= EDGE_WHITE) take(i);
  }
  for (const [x, y] of holes) {
    const i = y * width + x;
    if (!white[i] && light[i] >= EDGE_WHITE) take(i);
  }
  while (head < tail) {
    const i = queue[head++];
    const x = i % width;
    const near = [x > 0 ? i - 1 : -1, x < width - 1 ? i + 1 : -1, i >= width ? i - width : -1, i + width < count ? i + width : -1];
    for (const j of near) {
      if (j < 0 || white[j] || light[j] < LIGHTEST_SHADOW) continue;
      if (Math.abs(light[j] - light[i]) <= STEP) take(j);
    }
  }
  // The product's edge where it meets the white, one pixel, blended with it in the photo (a black
  // frame's edge a grey): taken out as the white is, so no pale line rims the product
  for (let i = 0; i < count; i++) {
    if (white[i]) continue;
    const x = i % width;
    if ((x > 0 && white[i - 1] === 1) || (x < width - 1 && white[i + 1] === 1) || (i >= width && white[i - width] === 1) || (i + width < count && white[i + width] === 1)) white[i] = 3;
  }
  for (let i = 0; i < count; i++) {
    if (white[i] !== 1 && white[i] !== 3) continue;
    const p = i * 4;
    // How much of it isn't the white, and what's left once the white's taken out (white = 255)
    const alpha = (255 - light[i]) / 255;
    for (let c = 0; c < 3; c++) data[p + c] = alpha > 0 ? Math.round(Math.max(0, data[p + c] - (1 - alpha) * 255) / alpha) : 0;
    data[p + 3] = Math.round(alpha * 255);
  }
  return { data, cleared: tail };
}
