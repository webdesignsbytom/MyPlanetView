// The print shop's drawing (src/utils/shop/shopDrawing.js): the print laid on the product's
// photo for the preview, a mug's band round its mug, and the file Printful prints. jsdom draws
// nothing, so every canvas gets the share card tests' fake context, which keeps each call.
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { MUG_BAND_SHARE, drawPrint, drawProductPreview, makePrintFile, mugBandAt, seenPrint, shopPictureFor } from '@/utils/shop/shopDrawing';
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
