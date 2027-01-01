// The shop adverts' product photos with nothing round them (31 Dec 2026, the user: "can you remove
// the white squares behind the products in the shop adverts?"): images/src/tools/lib/shopCutouts.mjs
import { describe, expect, it } from 'vitest';
import { CUTOUT_NAMES, HOLES, KEEP, clearWhite } from '../../../../images/src/tools/lib/shopCutouts.mjs';
import { SHOP_CUTOUTS } from '@/utils/shop/shopCutouts';

/** A `width` × `height` picture, each pixel the grey `greyAt(x, y)` gives, opaque. */
function picture(width, height, greyAt) {
  const data = new Uint8ClampedArray(width * height * 4);
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const p = (y * width + x) * 4;
      data.fill(greyAt(x, y), p, p + 3);
      data[p + 3] = 255;
    }
  }
  return data;
}
const pixel = (data, width, x, y) => Array.from(data.slice((y * width + x) * 4, (y * width + x) * 4 + 4));

describe('clearWhite', () => {
  it('takes out the white round a product, keeping the product', () => {
    // A black square on white
    const data = picture(20, 20, (x, y) => (x >= 5 && x < 15 && y >= 5 && y < 15 ? 0 : 255));
    const { cleared } = clearWhite(data, 20, 20);
    expect(cleared).toBe(400 - 100);
    expect(pixel(data, 20, 0, 0)[3]).toBe(0);
    expect(pixel(data, 20, 10, 10)).toEqual([0, 0, 0, 255]);
    // Its edge, black, stays black
    expect(pixel(data, 20, 5, 10)).toEqual([0, 0, 0, 255]);
  });

  it('turns a soft shadow on the white into a see-through dark', () => {
    // White fading to grey from the left (2 a pixel), then a product's step to a darker grey
    const data = picture(40, 4, (x) => (x < 30 ? 255 - 2 * x : 100));
    clearWhite(data, 40, 4);
    const shadow = pixel(data, 40, 20, 1);
    expect(shadow.slice(0, 3)).toEqual([0, 0, 0]);
    expect(shadow[3]).toBe(40);
    // The product, past the step, isn't the shadow
    expect(pixel(data, 40, 35, 1)).toEqual([100, 100, 100, 255]);
  });

  it('never takes what `keep` says is the product, even where it runs on into its shadow', () => {
    // A light grey product shading smoothly into the white
    const greyAt = (x) => Math.max(200, 255 - 2 * x);
    const bare = picture(60, 3, greyAt);
    clearWhite(bare, 60, 3);
    expect(pixel(bare, 60, 50, 1)[3]).toBeLessThan(255);
    const kept = picture(60, 3, greyAt);
    clearWhite(kept, 60, 3, { keep: (x) => x >= 40 });
    expect(pixel(kept, 60, 50, 1)).toEqual([200, 200, 200, 255]);
    expect(pixel(kept, 60, 0, 1)[3]).toBe(0);
  });

  it('takes out white the edges can\'t reach only from a hole given', () => {
    // White inside a black ring
    const ring = (x, y) => (x >= 3 && x < 17 && y >= 3 && y < 17 && !(x >= 6 && x < 14 && y >= 6 && y < 14) ? 0 : 255);
    const shut = picture(20, 20, ring);
    clearWhite(shut, 20, 20);
    expect(pixel(shut, 20, 10, 10)).toEqual([255, 255, 255, 255]);
    const open = picture(20, 20, ring);
    clearWhite(open, 20, 20, { holes: [[10, 10]] });
    expect(pixel(open, 20, 10, 10)[3]).toBe(0);
  });
});

describe('the photos measured', () => {
  it('keeps the mug\'s body and handle, not the hole through the handle or the white round it', () => {
    expect(KEEP.mug(407, 500)).toBe(true);
    expect(KEEP.mug(407, 268)).toBe(true);
    expect(KEEP.mug(60, 500)).toBe(true);
    expect(KEEP.mug(150, 500)).toBe(false);
    expect(KEEP.mug(20, 500)).toBe(false);
    expect(KEEP.mug(650, 500)).toBe(false);
    expect(KEEP.mug(220, 262)).toBe(false);
    expect(KEEP.mug(...HOLES.mug[0])).toBe(false);
  });

  it('keeps the canvas, front and sides, and nothing round it', () => {
    expect(KEEP.canvas(300, 500)).toBe(true);
    expect(KEEP.canvas(100, 500)).toBe(false);
    expect(KEEP.canvas(300, 820)).toBe(false);
  });

  it('has a cut-out for each photo the shop adverts draw', () => {
    expect([...CUTOUT_NAMES]).toEqual(['framed-black', 'canvas', 'mug']);
    expect(Object.keys(SHOP_CUTOUTS)).toEqual(CUTOUT_NAMES);
    for (const name of CUTOUT_NAMES) expect(SHOP_CUTOUTS[name]).toMatch(new RegExp(`cutout-${name}`));
  });
});
