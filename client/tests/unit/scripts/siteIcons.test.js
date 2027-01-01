// @vitest-environment node
import { readFileSync, existsSync } from 'node:fs';
import { inflateSync } from 'node:zlib';
import { describe, expect, it } from 'vitest';

// The favicons and phone icons (public/favicon/, the site's round stamp since 22 Dec 2026, made
// by images/src/tools/stamp-icons.mjs): every icon the web manifest (vite.config.js) and
// index.html name is there, at the size it's said to be, and the phone icons are opaque (iOS
// fills transparency with black).

const read = (rel) => readFileSync(new URL(`../../../${rel}`, import.meta.url));
const has = (rel) => existsSync(new URL(`../../../${rel}`, import.meta.url));

const manifestIcons = [...read('vite.config.js').toString().matchAll(/\{ src: '(\/favicon\/[^']+)', sizes: '([^']+)'/g)].map(
  ([, src, sizes]) => ({ file: `public${src}`, sizes: sizes.split(' ') }),
);

// A PNG's width, height and colour type (2: RGB, 6: RGBA) from its IHDR chunk
const pngHeader = (buf) => ({ size: `${buf.readUInt32BE(16)}x${buf.readUInt32BE(20)}`, colourType: buf.readUInt8(25) });

// An .ico's images: each entry's size (0 means 256) and its PNG
function icoImages(buf) {
  return Array.from({ length: buf.readUInt16LE(4) }, (_, i) => {
    const at = 6 + 16 * i;
    const side = buf.readUInt8(at) || 256;
    const start = buf.readUInt32LE(at + 12);
    return { size: `${side}x${side}`, png: buf.subarray(start, start + buf.readUInt32LE(at + 8)) };
  });
}

// A PNG's pixels (8-bit RGB or RGBA, as sharp writes them): `at(x, y)` gives [r, g, b]
function pngPixels(buf) {
  const width = buf.readUInt32BE(16);
  const height = buf.readUInt32BE(20);
  expect(buf.readUInt8(24)).toBe(8);
  const channels = { 2: 3, 6: 4 }[buf.readUInt8(25)];
  const chunks = [];
  for (let at = 8; at < buf.length; at += 12 + buf.readUInt32BE(at)) {
    if (buf.toString('ascii', at + 4, at + 8) === 'IDAT') chunks.push(buf.subarray(at + 8, at + 8 + buf.readUInt32BE(at)));
  }
  const raw = inflateSync(Buffer.concat(chunks));
  const stride = width * channels;
  const out = Buffer.alloc(height * stride);
  for (let y = 0; y < height; y++) {
    const filter = raw[y * (stride + 1)];
    for (let x = 0; x < stride; x++) {
      const a = x >= channels ? out[y * stride + x - channels] : 0;
      const b = y ? out[(y - 1) * stride + x] : 0;
      const c = x >= channels && y ? out[(y - 1) * stride + x - channels] : 0;
      const p = a + b - c;
      const paeth = Math.abs(p - a) <= Math.abs(p - b) && Math.abs(p - a) <= Math.abs(p - c) ? a : Math.abs(p - b) <= Math.abs(p - c) ? b : c;
      out[y * stride + x] = (raw[y * (stride + 1) + 1 + x] + [0, a, b, (a + b) >> 1, paeth][filter]) & 255;
    }
  }
  return { at: (x, y) => [...out.subarray((y * width + x) * channels, (y * width + x) * channels + 3)] };
}

// The stamp's inks (images/src/tools/stamp-icons.mjs: --atlas-night and --atlas-gold)
const NAVY = [4, 41, 91];
const GOLD = [237, 189, 100];
const near = (pixel, ink) => pixel.every((value, i) => Math.abs(value - ink[i]) <= 3);

describe('the site icons', () => {
  it('the manifest names the favicon, the two install icons and the maskable one', () => {
    expect(manifestIcons.map((icon) => icon.file)).toEqual([
      'public/favicon/favicon.ico',
      'public/favicon/web-app-manifest-192x192.png',
      'public/favicon/web-app-manifest-512x512.png',
      'public/favicon/web-app-manifest-maskable-512x512.png',
    ]);
  });

  it.each(manifestIcons)('$file is there at the sizes the manifest gives', ({ file, sizes }) => {
    const buf = read(file);
    if (file.endsWith('.ico')) {
      const images = icoImages(buf);
      expect(images.map((image) => image.size).sort()).toEqual([...sizes].sort());
      // Each entry holds a PNG of the size its entry says
      for (const image of images) expect(pngHeader(image.png).size).toBe(image.size);
    } else {
      expect([pngHeader(buf).size]).toEqual(sizes);
      expect(pngHeader(buf).colourType).toBe(2);
    }
  });

  it('every icon index.html links to is there', () => {
    const links = [...read('index.html').toString().matchAll(/<link rel="(?:icon|apple-touch-icon)" href="([^"]+)"/g)].map(([, href]) => href);
    expect(links).toContain('/favicon/apple-touch-icon.png');
    for (const href of links) expect(has(`public${href}`), href).toBe(true);
  });

  it("the phone's icon is 180 px square and opaque", () => {
    expect(pngHeader(read('public/favicon/apple-touch-icon.png'))).toEqual({ size: '180x180', colourType: 2 });
  });

  // 22 Dec 2026, the user's wish: each size drawn on its own pixel grid, so a line fills whole
  // rows or columns of pixels in one ink, never two half-tone rows
  it.each([
    // [size, the globe's middle columns, the equator's rows, the rows either side of it]
    [16, [7, 8], [7, 8], [6, 9]],
    [32, [14, 15, 16, 17], [15, 16], [14, 17]],
  ])("the %i px favicon's equator fills whole rows of pixels", (size, columns, equator, beside) => {
    const ico = icoImages(read('public/favicon/favicon.ico')).find((image) => image.size === `${size}x${size}`);
    const { at } = pngPixels(ico.png);
    for (const x of columns) {
      for (const y of equator) expect(near(at(x, y), NAVY), `${x},${y} navy`).toBe(true);
      for (const y of beside) expect(near(at(x, y), GOLD), `${x},${y} gold`).toBe(true);
    }
  });

  it("the 16 px favicon's meridians fill whole columns of pixels", () => {
    const { at } = pngPixels(icoImages(read('public/favicon/favicon.ico')).find((image) => image.size === '16x16').png);
    // The gold disc's rim, 5 or 10 both across and down: those pixels lie part on the disc, part
    // on the navy ground, as any circle's edge does, so they're a blend
    const rim = (x, y) => [5, 10].includes(x) && [5, 10].includes(y);
    for (const y of [5, 6, 9, 10]) {
      for (const x of [6, 9]) expect(near(at(x, y), NAVY), `${x},${y} navy`).toBe(true);
      for (const x of [5, 7, 8, 10]) if (!rim(x, y)) expect(near(at(x, y), GOLD), `${x},${y} gold`).toBe(true);
    }
  });

  it('the SVG favicon is drawn in shapes only: no picture inside it and no words needing a font', () => {
    const svg = read('public/favicon/favicon.svg').toString();
    expect(svg).toMatch(/^<svg [^>]*viewBox="0 0 32 32"/);
    expect(svg).not.toMatch(/<image|<text|data:/);
    expect(svg.length).toBeLessThan(2048);
  });

  // 26 Dec 2026, the user's word: the stamp is the logo, and the traveller artwork (480 × 320) is
  // gone. brand/logo.png is the emails' logo and the structured data's
  it('the logo is the stamp: 480 px square, opaque, gold ink on the navy ground', () => {
    const buf = read('public/brand/logo.png');
    expect(pngHeader(buf)).toEqual({ size: '480x480', colourType: 2 });
    const { at } = pngPixels(buf);
    const corner = at(2, 2);
    expect(corner[2] > corner[0] + 30 && corner[2] < 120, `corner ${corner}`).toBe(true);
    let gold = 0;
    for (let y = 0; y < 480; y += 4) for (let x = 0; x < 480; x += 4) if (near(at(x, y), GOLD)) gold++;
    expect(gold / (120 * 120)).toBeGreaterThan(0.02);
  });

  it('nothing is left of the old logo or the tool that made it', () => {
    for (const file of ['src/assets/images/brand/logo-480.webp', 'src/assets/images/brand/emblem-256.webp', '../images/src/tools/brand-assets.mjs']) {
      expect(has(file), file).toBe(false);
    }
  });
});
