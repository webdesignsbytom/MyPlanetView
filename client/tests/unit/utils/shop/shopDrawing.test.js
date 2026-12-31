// The print shop's drawing (src/utils/shop/shopDrawing.js): the print laid on the product's
// photo for the preview, a mug's band round its mug, and the file Printful prints. jsdom draws
// nothing, so every canvas gets the share card tests' fake context, which keeps each call.
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { MUG_BAND_SHARE, drawPrint, drawProductPreview, makePrintFile, mirrorEdges, mugBandAt, seenPrint, shopPictureFor } from '@/utils/shop/shopDrawing';
import { withFace } from '@/utils/shop/shopRules';
import { SHOP_PICTURES } from '@/utils/shop/shopPictures';
import { shopProductFor, shopVariantFor } from '@/utils/shop/shopProducts';
import { SHOP_COLOURS } from '@/utils/constants/brandColours';
import { fakeContext } from '../shareCard/fakeCanvas';

let contexts = new Map();
const contextOf = (canvas) => {
  if (!contexts.has(canvas)) contexts.set(canvas, fakeContext(canvas));
  return contexts.get(canvas);
};
let blobFor;

beforeEach(() => {
  contexts = new Map();
  vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockImplementation(function () {
    return contextOf(this);
  });
  blobFor = () => new Blob(['jpeg'], { type: 'image/jpeg' });
  vi.spyOn(HTMLCanvasElement.prototype, 'toBlob').mockImplementation(function (done) {
    done(blobFor(this));
  });
});
afterEach(() => vi.restoreAllMocks());

const product = (key) => shopProductFor(key);
const printFileOf = (key, id) => ({ ...shopVariantFor(product(key), id).printFile, dpi: 300 });
const draws = (ctx, source) => ctx.calls.filter((call) => call.name === 'drawImage' && (!source || call.args[0] === source));

// Where each drawImage lands on the canvas: its source rectangle, and its destination's box
// once the transforms are applied, with whether it was flipped across or up and down
function landings(ctx) {
  let m = [1, 0, 0, 1, 0, 0];
  const saved = [];
  const at = (x, y) => [m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]];
  const out = [];
  for (const { name, args } of ctx.calls) {
    if (name === 'save') saved.push([...m]);
    else if (name === 'restore') m = saved.pop();
    else if (name === 'translate') m = [m[0], m[1], m[2], m[3], m[4] + m[0] * args[0] + m[2] * args[1], m[5] + m[1] * args[0] + m[3] * args[1]];
    else if (name === 'scale') m = [m[0] * args[0], m[1] * args[0], m[2] * args[1], m[3] * args[1], m[4], m[5]];
    else if (name === 'rotate') {
      const [cos, sin] = [Math.cos(args[0]), Math.sin(args[0])];
      m = [m[0] * cos + m[2] * sin, m[1] * cos + m[3] * sin, m[2] * cos - m[0] * sin, m[3] * cos - m[1] * sin, m[4], m[5]];
    } else if (name === 'drawImage') {
      const [source, sx, sy, sw, sh, dx, dy, dw, dh] = args;
      const [x1, y1] = at(dx, dy);
      const [x2, y2] = at(dx + dw, dy + dh);
      const round = (n) => Math.round(n * 1000) / 1000;
      out.push({ source, from: [sx, sy, sw, sh], to: [round(Math.min(x1, x2)), round(Math.min(y1, y2)), round(Math.abs(x2 - x1)), round(Math.abs(y2 - y1))], flippedAcross: m[0] < 0, flippedDown: m[3] < 0 });
    }
  }
  return out;
}

describe('the product photos', () => {
  it('draws a framed poster in its frame’s colour, the rest on their own photo', () => {
    const framed = product('framed-poster');
    expect(shopPictureFor(framed, { frame: 'oak' })).toBe(SHOP_PICTURES['framed-oak']);
    expect(shopPictureFor(framed, {})).toBe(SHOP_PICTURES['framed-black']);
    expect(shopPictureFor(product('mug'), null)).toBe(SHOP_PICTURES.mug);
    expect(shopPictureFor(null, null)).toBeNull();
  });
});

describe('a mug’s band', () => {
  const cylinder = SHOP_PICTURES.mug.cylinder;

  it('shows its first half on the side in view, its middle across from the handle', () => {
    expect(mugBandAt(cylinder.cx - cylinder.r, cylinder)).toBeLessThan(0);
    expect(mugBandAt(cylinder.cx + cylinder.r, cylinder)).toBeCloseTo(0.5, 5);
    expect(mugBandAt(cylinder.cx + cylinder.r * 10, cylinder)).toBeCloseTo(0.5, 5);
    const middle = mugBandAt(cylinder.cx, cylinder);
    expect(middle).toBeCloseTo((0.25 - (1 - MUG_BAND_SHARE) / 2) / MUG_BAND_SHARE, 5);
  });

  it('runs on as the mug turns, never back', () => {
    let last = -Infinity;
    for (let x = cylinder.cx - cylinder.r; x <= cylinder.cx + cylinder.r; x += 7) {
      const at = mugBandAt(x, cylinder);
      expect(at).toBeGreaterThanOrEqual(last);
      last = at;
    }
  });
});

describe('drawPrint', () => {
  const box = { sx: 10, sy: 20, sw: 300, sh: 400 };
  const source = { width: 1000, height: 1000 };

  it('fills the print with the picture on white paper', () => {
    const ctx = fakeContext();
    drawPrint(ctx, source, box, { copies: 1 }, 600, 800);
    expect(ctx.calls[0]).toMatchObject({ name: 'fillRect', args: [0, 0, 600, 800], fillStyle: SHOP_COLOURS.paper });
    expect(draws(ctx).map((call) => call.args)).toEqual([[source, 10, 20, 300, 400, 0, 0, 600, 800]]);
  });

  it('turns it a quarter clockwise into an upright file', () => {
    const ctx = fakeContext();
    drawPrint(ctx, source, box, { copies: 1 }, 600, 800, { turn: true });
    expect(ctx.calls.find((call) => call.name === 'rotate').args[0]).toBeCloseTo(Math.PI / 2);
    expect(ctx.calls.find((call) => call.name === 'translate').args).toEqual([600, 0]);
    expect(draws(ctx)[0].args.slice(5)).toEqual([0, 0, 800, 600]);
  });

  it('fills only the front inside a canvas’s wrap, then mirrors the front’s edges round it', () => {
    const canvas = { width: 1100, height: 1300 };
    const ctx = fakeContext(canvas);
    const face = { x: 150, y: 150, width: 800, height: 1000 };
    drawPrint(ctx, source, box, { copies: 1 }, 1100, 1300, { face });
    const [front, left, right, top, bottom] = landings(ctx);
    expect(front).toMatchObject({ source, from: [10, 20, 300, 400], to: [150, 150, 800, 1000] });
    expect(left).toMatchObject({ source: canvas, from: [150, 150, 150, 1000], to: [0, 150, 150, 1000], flippedAcross: true });
    expect(right).toMatchObject({ source: canvas, from: [800, 150, 150, 1000], to: [950, 150, 150, 1000], flippedAcross: true });
    expect(top).toMatchObject({ source: canvas, from: [0, 150, 1100, 150], to: [0, 0, 1100, 150], flippedDown: true });
    expect(bottom).toMatchObject({ source: canvas, from: [0, 1000, 1100, 150], to: [0, 1150, 1100, 150], flippedDown: true });
  });

  it('turns a picture into a front that lies on its side', () => {
    const ctx = fakeContext({ width: 1300, height: 1100 });
    drawPrint(ctx, source, box, { copies: 1 }, 1300, 1100, { turn: true, face: { x: 150, y: 150, width: 1000, height: 800 } });
    expect(landings(ctx)[0]).toMatchObject({ source, to: [150, 150, 1000, 800] });
  });

  it('mirrors no more than the front holds, and nothing where there’s no edge', () => {
    const ctx = fakeContext({ width: 100, height: 100 });
    mirrorEdges(ctx, { x: 0, y: 0, width: 100, height: 100 }, 100, 100);
    expect(draws(ctx)).toHaveLength(0);
    const wide = fakeContext({ width: 300, height: 100 });
    mirrorEdges(wide, { x: 100, y: 0, width: 60, height: 100 }, 300, 100);
    expect(landings(wide).map((landing) => landing.from[2])).toEqual([60, 60]);
  });

  it('puts a mug’s two copies a quarter of the way in from each end', () => {
    const ctx = fakeContext();
    drawPrint(ctx, source, box, { copies: 2 }, 1000, 400);
    expect(draws(ctx).map((call) => call.args.slice(5))).toEqual([
      [40, 0, 420, 400],
      [540, 0, 420, 400],
    ]);
  });
});

describe('seenPrint', () => {
  it('is a landscape poster’s way round, never turned', () => {
    const source = { width: 6000, height: 4000 };
    const canvas = seenPrint(source, product('poster'), printFileOf('poster', 8947), { orientation: 'landscape', crop: undefined, maxEdge: 1000 });
    expect([canvas.width, canvas.height]).toEqual([1000, 700]);
    expect(contextOf(canvas).calls.some((call) => call.name === 'rotate')).toBe(false);
  });

  it('is a mug’s whole band, with two copies on it for both sides', () => {
    const canvas = seenPrint({ width: 3000, height: 2000 }, product('mug'), printFileOf('mug', 1320), { layout: 'twice', maxEdge: 1000 });
    expect([canvas.width, canvas.height]).toEqual([1000, 389]);
    expect(draws(contextOf(canvas))).toHaveLength(2);
  });
});

describe('drawProductPreview', () => {
  const base = { width: 700, height: 1000 };

  it('lays an upright print on its product, stretched to the print’s shape, and crops round it', () => {
    const seen = { width: 700, height: 1000 };
    const canvas = document.createElement('canvas');
    const span = drawProductPreview(canvas, base, SHOP_PICTURES.poster, seen);
    expect(span.x / span.y).toBeCloseTo(0.7, 5);
    const room = 0.13 * Math.max(span.x, span.y);
    expect(canvas.width).toBe(Math.round(span.x + 2 * room));
    expect(canvas.height).toBe(Math.round(span.y + 2 * room));
    expect(contextOf(canvas).calls[0]).toMatchObject({ name: 'fillRect', fillStyle: SHOP_COLOURS.paper });
  });

  // 31 Dec 2026, the user: "can you remove the white squares behind the products in the shop adverts?"
  it('with `clear`, draws on nothing: no paper under a photo with nothing round the product', () => {
    const seen = { width: 700, height: 1000 };
    const canvas = document.createElement('canvas');
    drawProductPreview(canvas, base, SHOP_PICTURES.poster, seen, { clear: true });
    expect(contextOf(canvas).calls.some((call) => call.name === 'fillRect')).toBe(false);
    expect(contextOf(canvas).calls.some((call) => call.name === 'drawImage')).toBe(true);
  });

  it('turns the product’s photo on its side for a landscape print', () => {
    const seen = { width: 1000, height: 700 };
    const canvas = document.createElement('canvas');
    const span = drawProductPreview(canvas, base, SHOP_PICTURES.poster, seen);
    expect(span.x / span.y).toBeCloseTo(1000 / 700, 5);
    expect(canvas.width).toBeGreaterThan(canvas.height);
  });

  it('wraps a mug’s band round the mug, a column at a time, and keeps the handle in view', () => {
    const band = { width: 2700, height: 1050 };
    const canvas = document.createElement('canvas');
    const { cx, r, top, bottom } = SHOP_PICTURES.mug.cylinder;
    const span = drawProductPreview(canvas, base, SHOP_PICTURES.mug, band);
    expect(span).toEqual({ x: 4 * r, y: bottom - top });
    expect([canvas.width, canvas.height]).toEqual([Math.round(3.3 * r), Math.round(bottom - top + 0.55 * r)]);
    // The band's columns, drawn onto the whole photo before it's cropped
    const columns = [...contexts.values()].flatMap((ctx) => draws(ctx, band));
    expect(columns.length).toBeGreaterThan(100);
    for (const { args } of columns) {
      expect(args[1]).toBeGreaterThanOrEqual(0);
      expect(args[1] + args[3]).toBeLessThanOrEqual(band.width + 0.5);
      expect(args[5]).toBeGreaterThanOrEqual(cx - r);
      expect(args[5]).toBeLessThan(cx + r);
    }
  });
});

describe('makePrintFile', () => {
  it('turns a landscape poster into Printful’s upright file, as a JPEG', async () => {
    const source = { width: 6000, height: 4000 };
    const file = await makePrintFile(source, product('poster'), printFileOf('poster', 8947), { orientation: 'landscape', layout: null });
    expect(file).toEqual({ blob: expect.any(Blob), width: 2480, height: 3543, contentType: 'image/jpeg' });
    const [canvas] = HTMLCanvasElement.prototype.toBlob.mock.contexts;
    expect(HTMLCanvasElement.prototype.toBlob.mock.calls[0].slice(1)).toEqual(['image/jpeg', 0.92]);
    expect(contextOf(canvas).calls.find((call) => call.name === 'rotate').args[0]).toBeCloseTo(Math.PI / 2);
  });

  it('makes a canvas’s file at Printful’s size, the picture on its front and its wrap mirrored', async () => {
    const canvasProduct = product('canvas');
    const live = withFace(canvasProduct, shopVariantFor(canvasProduct, 19293), { width: 3900, height: 3300, dpi: 300 });
    const source = { width: 4800, height: 6000 };
    const file = await makePrintFile(source, canvasProduct, live, { orientation: 'portrait' });
    expect([file.width, file.height]).toEqual([3900, 3300]);
    const [made] = HTMLCanvasElement.prototype.toBlob.mock.contexts;
    const [front, ...edges] = landings(contextOf(made));
    // The upright picture turned onto the front, which lies on its side in the file
    expect(front).toMatchObject({ source, to: [450, 450, 3000, 2400] });
    expect(edges).toHaveLength(4);
    expect(edges.every((edge) => edge.source === made)).toBe(true);
  });

  it('scales a canvas’s front with its file when the picture is smaller', async () => {
    const canvasProduct = product('canvas');
    const live = withFace(canvasProduct, shopVariantFor(canvasProduct, 19293), { width: 3300, height: 3900, dpi: 300 });
    const file = await makePrintFile({ width: 1200, height: 1500 }, canvasProduct, live, { orientation: 'portrait' });
    expect([file.width, file.height]).toEqual([1650, 1950]);
    const [made] = HTMLCanvasElement.prototype.toBlob.mock.contexts;
    expect(landings(contextOf(made))[0].to).toEqual([225, 225, 1200, 1500]);
  });

  it('is never bigger than the picture can fill', async () => {
    const file = await makePrintFile({ width: 1200, height: 1600 }, product('poster'), printFileOf('poster', 8947), { orientation: 'portrait' });
    expect(file.width).toBeLessThan(2480);
    expect(file.width / file.height).toBeCloseTo(2480 / 3543, 2);
  });

  it('says so when the browser can’t make the file', async () => {
    blobFor = () => null;
    await expect(makePrintFile({ width: 6000, height: 4000 }, product('poster'), printFileOf('poster', 8947), { orientation: 'portrait' })).rejects.toThrow(/couldn’t be made into a print file/);
  });
});
