// The Map Poster's sizes and print file (utils/poster/posterSizes.js) and what goes on it
// (posterOptions.js); its picture, the ticket, is tested with the others (ticketPictures.test.js)
import { beforeEach, describe, expect, it, vi } from 'vitest';
import {
  CUSTOM_SIZE,
  POSTER_SIZES,
  PRINT_DPI,
  WALLPAPER_SIZES,
  customSize,
  isWallpaper,
  parseCustomSize,
  posterFilePart,
  posterPixels,
  posterPng,
  posterSize,
  printablePixels,
  sizeShape,
} from '@/utils/poster/posterSizes';
import { mapPosterOptions, posterFileBase, posterSubtitle } from '@/utils/poster/posterOptions';
import { pngInfo } from '@/utils/poster/pngDpi';
import { fakeContext } from '../shareCard/fakeCanvas';

// The largest canvas this pretend browser can draw, in pixels
let canvasLimit;

beforeEach(() => {
  canvasLimit = Infinity;
  vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockImplementation(function () {
    const canvas = this;
    const ctx = fakeContext(canvas);
    ctx.getImageData = () => ({ data: [0, 0, 0, canvas.width * canvas.height <= canvasLimit ? 255 : 0] });
    return ctx;
  });
});

const readBytes = (blob) =>
  new Promise((resolve) => {
    const reader = new FileReader();
    reader.onload = () => resolve(new Uint8Array(reader.result));
    reader.readAsArrayBuffer(blob);
  });

describe('paper sizes', () => {
  it('lists landscape sizes, A3 for an unknown one', () => {
    expect(POSTER_SIZES.map((s) => s.id)).toEqual(['A4', 'A3', 'A2', '70x50']);
    for (const size of POSTER_SIZES) expect(size.mm[0]).toBeGreaterThan(size.mm[1]);
    expect(posterSize('A2').id).toBe('A2');
    expect(posterSize('B5').id).toBe('A3');
    expect(posterFilePart('A2')).toBe('A2');
  });

  it('works out the pixels at a print resolution', () => {
    expect(PRINT_DPI).toBe(300);
    expect(posterPixels('A4')).toEqual({ width: 3508, height: 2480 });
    expect(posterPixels('70x50', 150)).toEqual({ width: 4134, height: 2953 });
  });

  // 27 Nov 2026, the user's wish: a custom size option
  it('makes a custom size of any shape, to a millimetre, wide or tall', () => {
    const size = customSize(60, 40);
    expect(size).toEqual({ id: CUSTOM_SIZE, label: '60 × 40 cm', file: '60x40cm', mm: [600, 400] });
    expect(posterSize(size)).toBe(size);
    expect(posterFilePart(size)).toBe('60x40cm');
    expect(posterPixels(size)).toEqual({ width: 7087, height: 4724 });
    expect(customSize(29.74, 42.06)).toMatchObject({ label: '29.7 × 42.1 cm', file: '29.7x42.1cm', mm: [297, 421] });
    expect(posterPixels(customSize(30, 40))).toEqual({ width: 3543, height: 4724 });
  });

  it('reads the custom size typed in, or says what’s wrong with it', () => {
    expect(parseCustomSize('60', '40')).toEqual({ size: customSize(60, 40) });
    expect(parseCustomSize(' 42,5 ', '29.7')).toEqual({ size: customSize(42.5, 29.7) });
    expect(parseCustomSize('10', '150').size.mm).toEqual([100, 1500]);
    expect(parseCustomSize('', '40')).toEqual({ error: 'Type the width and the height in centimetres.' });
    expect(parseCustomSize('60', ' ')).toEqual({ error: 'Type the width and the height in centimetres.' });
    expect(parseCustomSize('60cm', '40')).toEqual({ error: 'The width and the height are numbers of centimetres, such as 60 or 42.5.' });
    expect(parseCustomSize('-5', '40').error).toMatch(/^The width and the height are numbers/);
    expect(parseCustomSize('9.9', '40')).toEqual({ error: 'Each side is 10 to 150 cm.' });
    expect(parseCustomSize('60', '150.1')).toEqual({ error: 'Each side is 10 to 150 cm.' });
  });
});

// 10 Dec 2026, job 7: the poster as a phone's or a computer's wallpaper
describe('wallpaper sizes', () => {
  it('lists a phone’s, tall, and a computer’s, 16:9, in pixels', () => {
    expect(WALLPAPER_SIZES.map((s) => [s.id, s.px, s.wallpaper])).toEqual([
      ['phone', [1290, 2796], 'phone'],
      ['desktop', [3840, 2160], 'desktop'],
    ]);
    expect(posterSize('phone').id).toBe('phone');
    expect(posterSize(WALLPAPER_SIZES[1])).toBe(WALLPAPER_SIZES[1]);
    expect(isWallpaper('phone')).toBe(true);
    expect(isWallpaper('A3')).toBe(false);
    expect(isWallpaper(customSize(30, 40))).toBe(false);
    expect(sizeShape('desktop')).toEqual([3840, 2160]);
    expect(sizeShape('A4')).toEqual([297, 210]);
    expect(posterFilePart('phone')).toBe('wallpaper-phone');
    expect(posterFilePart('desktop')).toBe('wallpaper-desktop');
  });

  it('keeps a screen’s pixels whatever the resolution, and says none', () => {
    expect(posterPixels('phone')).toEqual({ width: 1290, height: 2796 });
    expect(posterPixels('desktop', 100)).toEqual({ width: 3840, height: 2160 });
    expect(printablePixels('phone')).toEqual({ width: 1290, height: 2796, dpi: null });
    expect(printablePixels('desktop')).toEqual({ width: 3840, height: 2160, dpi: null });
    // A canvas too small for it: never a smaller wallpaper
    canvasLimit = 1000 * 1000;
    expect(printablePixels('phone')).toBeNull();
  });
});

describe('printablePixels', () => {
  it('gives 300 dpi where the browser can draw it', () => {
    expect(printablePixels('A3')).toEqual({ ...posterPixels('A3', 300), dpi: 300 });
  });

  it('steps down to the best this browser’s canvas takes', () => {
    canvasLimit = 4000 * 3000;
    const { width, height } = posterPixels('A3', 200);
    expect(printablePixels('A3')).toEqual({ width, height, dpi: 200 });
  });

  it('takes a custom size, down to 100 dpi for the biggest', () => {
    expect(printablePixels(customSize(30, 40))).toEqual({ width: 3543, height: 4724, dpi: 300 });
    canvasLimit = 6000 * 6000;
    expect(printablePixels(customSize(150, 150))).toEqual({ width: 5906, height: 5906, dpi: 100 });
  });

  it('gives null when even 100 dpi won’t fit, or there’s no canvas', () => {
    canvasLimit = 100;
    expect(printablePixels('A2')).toBeNull();
    HTMLCanvasElement.prototype.getContext.mockReturnValue(null);
    expect(printablePixels('A4')).toBeNull();
  });
});

describe('posterPng', () => {
  it('makes the canvas a PNG that says its print resolution', async () => {
    const png = await import('node:zlib').then(({ deflateSync, crc32 }) => {
      const u32 = (n) => [(n >>> 24) & 255, (n >>> 16) & 255, (n >>> 8) & 255, n & 255];
      const chunk = (type, data) => {
        const body = [...Array.from(type, (c) => c.charCodeAt(0)), ...data];
        return [...u32(data.length), ...body, ...u32(crc32(Uint8Array.from(body)))];
      };
      return Uint8Array.from([
        ...[137, 80, 78, 71, 13, 10, 26, 10],
        ...chunk('IHDR', [...u32(3), ...u32(2), 8, 6, 0, 0, 0]),
        ...chunk('IDAT', [...deflateSync(new Uint8Array(26))]),
        ...chunk('IEND', []),
      ]);
    });
    const canvas = { toBlob: (callback, type) => callback({ type, arrayBuffer: async () => png.buffer }) };
    const blob = await posterPng(canvas, 250);
    expect(blob.type).toBe('image/png');
    expect(pngInfo(await readBytes(blob))).toEqual({ width: 3, height: 2, dpi: 250 });
  });

  it('leaves a wallpaper’s PNG as the canvas made it, with no print resolution', async () => {
    const made = new Blob(['png'], { type: 'image/png' });
    expect(await posterPng({ toBlob: (callback) => callback(made) }, null)).toBe(made);
  });

  it('says when the browser couldn’t make it', async () => {
    await expect(posterPng({ toBlob: (callback) => callback(null) })).rejects.toThrow('The poster couldn’t be made: try a smaller size.');
  });
});

describe('posterOptions', () => {
  it('words the numbers line', () => {
    expect(posterSubtitle({ countries: 8, continents: 2, countriesInWorld: 228 })).toBe('8 countries · 2 continents · 3.5% of the world');
    expect(posterSubtitle({ countries: 1, continents: 1 })).toBe('1 country · 1 continent');
    expect(posterSubtitle({ countries: 0, continents: 0, countriesInWorld: 228 })).toBe('0 countries · 0 continents');
    expect(posterSubtitle(null)).toBe('');
  });

  it('makes a safe file name from the map’s name', () => {
    expect(posterFileBase('Charlie & Alex’s travels')).toBe('charlie-alex-s-travels');
    expect(posterFileBase('Ålesund – Café')).toBe('alesund-cafe');
    expect(posterFileBase('')).toBe('my-map');
    expect(posterFileBase('!!!')).toBe('my-map');
    expect(posterFileBase('a'.repeat(80))).toHaveLength(60);
  });

  it('takes the map’s name, its numbers and their line, the places visited or lived in, and the file’s name', () => {
    const map = {
      name: 'Our map',
      splitUk: 1,
      stats: { countries: 2, continents: 1 },
      visits: [
        { countryCode: 'FR', status: 'VISITED' },
        { countryCode: 'ES', status: 'LIVED' },
        { countryCode: 'JP', status: 'WANT_TO_GO' },
      ],
    };
    expect(mapPosterOptions(map)).toEqual({
      title: 'Our map',
      subtitle: '2 countries · 1 continent',
      stats: { countries: 2, continents: 1 },
      highlight: ['FR', 'ES'],
      splitUk: true,
      fileBase: 'our-map',
    });
    expect(mapPosterOptions({ name: 'x' })).toMatchObject({ highlight: [], stats: null, splitUk: false });
  });
});
