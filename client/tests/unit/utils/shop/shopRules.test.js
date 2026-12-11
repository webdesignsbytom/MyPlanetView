// @vitest-environment node
// The print shop's rules in the browser (src/utils/shop/shopRules.js; docs/API.md "The print
// shop"): which way round a print goes, the part of a picture it shows, how sharp it prints, and
// the print file's size.
import { describe, expect, it } from 'vitest';
import {
  FULL_CROP,
  MAX_ZOOM,
  MIN_DPI,
  GOOD_DPI,
  PRINT_FILE_MAX_PIXELS,
  canTurn,
  cropBox,
  dpiQuality,
  formatPence,
  fromPrice,
  moveCrop,
  pictureOrientation,
  printDpi,
  printFileSize,
  printTarget,
  shopReference,
  variantFit,
} from '@/utils/shop/shopRules';
import { shopProductFor, shopVariantFor } from '@/utils/shop/shopProducts';

const product = (key) => shopProductFor(key);
const fileOf = (key, id) => ({ ...shopVariantFor(product(key), id).printFile, dpi: 300 });
const SMALL_POSTER = fileOf('poster', 8947); // 21 × 30 cm
const A1_POSTER = fileOf('poster', 19515);
const SQUARE_CANVAS = fileOf('canvas', 823);
const MUG = fileOf('mug', 1320);
const POSTCARD = fileOf('postcard', 11513);

describe('which way round', () => {
  it('reads a picture’s own way round', () => {
    expect(pictureOrientation({ width: 4000, height: 3000 })).toBe('landscape');
    expect(pictureOrientation({ width: 3000, height: 4000 })).toBe('portrait');
    expect(pictureOrientation({ width: 3000, height: 3000 })).toBe('portrait');
    expect(pictureOrientation(null)).toBe('portrait');
  });

  it('turns a print only where its product does and it isn’t square', () => {
    expect(canTurn(product('poster'), SMALL_POSTER)).toBe(true);
    expect(canTurn(product('canvas'), SQUARE_CANVAS)).toBe(false);
    expect(canTurn(product('mug'), MUG)).toBe(false);
  });
});

describe('printTarget', () => {
  it('keeps an upright poster as Printful’s file', () => {
    expect(printTarget(product('poster'), SMALL_POSTER, { orientation: 'portrait' })).toEqual({ width: 2480, height: 3543, turned: false, copies: 1 });
  });

  it('lays a landscape poster on its side, turned into the upright file', () => {
    expect(printTarget(product('poster'), SMALL_POSTER, { orientation: 'landscape' })).toEqual({ width: 3543, height: 2480, turned: true, copies: 1 });
  });

  it('turns a postcard’s landscape file for an upright picture', () => {
    expect(printTarget(product('postcard'), POSTCARD, { orientation: 'landscape' })).toEqual({ width: 1800, height: 1200, turned: false, copies: 1 });
    expect(printTarget(product('postcard'), POSTCARD, { orientation: 'portrait' })).toEqual({ width: 1200, height: 1800, turned: true, copies: 1 });
  });

  it('never turns a square canvas', () => {
    expect(printTarget(product('canvas'), SQUARE_CANVAS, { orientation: 'landscape' })).toEqual({ ...SQUARE_CANVAS, dpi: undefined, turned: false, copies: 1, width: 3600, height: 3600 });
  });

  it('wraps a mug’s picture round its band, or puts two copies on it', () => {
    expect(printTarget(product('mug'), MUG, { layout: 'wrap' })).toEqual({ width: 2700, height: 1050, turned: false, copies: 1 });
    expect(printTarget(product('mug'), MUG, { layout: 'twice' })).toEqual({ width: 1134, height: 1050, turned: false, copies: 2 });
  });
});

describe('cropBox and moveCrop', () => {
  const picture = { width: 4000, height: 3000 };

  it('takes the biggest window of the print’s shape, in the middle', () => {
    expect(cropBox(picture, 2 / 3)).toEqual({ sx: 1000, sy: 0, sw: 2000, sh: 3000 });
    expect(cropBox(picture, 2)).toEqual({ sx: 0, sy: 500, sw: 4000, sh: 2000 });
  });

  it('zooms in, at most MAX_ZOOM, and never past the picture’s edges', () => {
    expect(cropBox(picture, 2 / 3, { x: 0.5, y: 0.5, zoom: 2 })).toEqual({ sx: 1500, sy: 750, sw: 1000, sh: 1500 });
    expect(cropBox(picture, 2 / 3, { x: 0, y: 0, zoom: 2 })).toMatchObject({ sx: 0, sy: 0 });
    expect(cropBox(picture, 2 / 3, { x: 1, y: 1, zoom: 2 })).toMatchObject({ sx: 3000, sy: 1500 });
    expect(cropBox(picture, 1, { x: 0.5, y: 0.5, zoom: 99 }).sw).toBe(3000 / MAX_ZOOM);
    expect(cropBox(picture, 1, { x: 0.5, y: 0.5, zoom: 0.2 }).sw).toBe(3000);
  });

  it('moves a crop only as far as its window stays inside', () => {
    expect(moveCrop(picture, 2 / 3, FULL_CROP, 0.5, 0.2)).toEqual({ x: 0.75, y: 0.5, zoom: 1 });
    expect(moveCrop(picture, 2 / 3, FULL_CROP, -0.1, 0)).toEqual({ x: 0.4, y: 0.5, zoom: 1 });
    expect(moveCrop(picture, 2 / 3, { x: 0.5, y: 0.5, zoom: 2 }, 0, -1)).toEqual({ x: 0.5, y: 0.25, zoom: 2 });
  });
});

describe('how sharp it prints', () => {
  it('counts the picture’s pixels to an inch of the print', () => {
    expect(printDpi({ sw: 2480 }, { width: 2480 }, 300)).toBe(300);
    expect(printDpi({ sw: 1240 }, { width: 2480 }, 300)).toBe(150);
    expect(printDpi({ sw: 1240 }, { width: 2480 })).toBe(150);
    expect(printDpi({ sw: 1240 }, { width: 0 }, 300)).toBe(0);
  });

  it('is good from GOOD_DPI, soft from MIN_DPI, and poor below it', () => {
    expect([GOOD_DPI, MIN_DPI]).toEqual([150, 100]);
    expect(dpiQuality(300)).toBe('good');
    expect(dpiQuality(150)).toBe('good');
    expect(dpiQuality(149.9)).toBe('soft');
    expect(dpiQuality(100)).toBe('soft');
    expect(dpiQuality(99.9)).toBe('poor');
  });

  it('offers a phone’s small picture on a small poster, softly, but never on A1', () => {
    const picture = { width: 1200, height: 1600 };
    expect(variantFit(product('poster'), SMALL_POSTER, picture, { orientation: 'portrait' }).quality).toBe('soft');
    expect(variantFit(product('poster'), A1_POSTER, picture, { orientation: 'portrait' }).quality).toBe('poor');
    expect(variantFit(product('poster'), SMALL_POSTER, { width: 4000, height: 6000 }, { orientation: 'portrait' })).toEqual({ dpi: expect.any(Number), quality: 'good' });
  });

  it('asks twice as many pixels of a mug’s picture all the way round as on each side', () => {
    const picture = { width: 2000, height: 1000 };
    const wrap = variantFit(product('mug'), MUG, picture, { layout: 'wrap' });
    const twice = variantFit(product('mug'), MUG, picture, { layout: 'twice' });
    expect(twice.dpi).toBeGreaterThan(wrap.dpi);
  });
});

describe('printFileSize', () => {
  it('is Printful’s when the picture fills it', () => {
    const target = printTarget(product('poster'), SMALL_POSTER, { orientation: 'portrait' });
    expect(printFileSize(SMALL_POSTER, target, { sw: 5000 })).toEqual({ width: 2480, height: 3543 });
  });

  it('never enlarges the picture, keeping the file’s shape', () => {
    const target = printTarget(product('poster'), SMALL_POSTER, { orientation: 'portrait' });
    expect(printFileSize(SMALL_POSTER, target, { sw: 1240 })).toEqual({ width: 1240, height: 1772 });
  });

  it('stays inside what a phone’s browser can draw', () => {
    const target = printTarget(product('poster'), A1_POSTER, { orientation: 'portrait' });
    const size = printFileSize(A1_POSTER, target, { sw: 20000 });
    expect(size.width * size.height).toBeLessThanOrEqual(PRINT_FILE_MAX_PIXELS + size.width + size.height);
    expect(size.width / size.height).toBeCloseTo(A1_POSTER.width / A1_POSTER.height, 3);
  });
});

describe('money and names', () => {
  it('writes a price in pounds, or another currency', () => {
    expect(formatPence(1299)).toBe('£12.99');
    expect(formatPence(100000, 'GBP')).toBe('£1,000.00');
    expect(formatPence(1299, 'usd')).toMatch(/\$12\.99/);
    expect(formatPence(1299, 'zz')).toBe('12.99 ZZ');
  });

  it('finds a product’s lowest price', () => {
    expect(fromPrice({ variants: [{ pricePence: 1299 }, { pricePence: 899 }, { pricePence: null }] })).toBe(899);
    expect(fromPrice({ variants: [] })).toBeNull();
    expect(fromPrice(null)).toBeNull();
  });

  it('names an order SO and its id’s first eight', () => {
    expect(shopReference('3f2a9c1b-7d4e-4b8a-9c0d-1e2f3a4b5c6d')).toBe('SO-3F2A9C1B');
  });
});
