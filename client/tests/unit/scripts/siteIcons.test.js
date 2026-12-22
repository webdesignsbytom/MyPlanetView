// @vitest-environment node
import { readFileSync, existsSync } from 'node:fs';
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

  it('the SVG favicon is drawn in shapes only: no picture inside it and no words needing a font', () => {
    const svg = read('public/favicon/favicon.svg').toString();
    expect(svg).toMatch(/^<svg [^>]*viewBox="0 0 64 64"/);
    expect(svg).not.toMatch(/<image|<text|data:/);
    expect(svg.length).toBeLessThan(2048);
  });
});
