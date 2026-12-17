// A page hero's prints' photos (src/utils/layout/heroPrints.js; the bucket list's and the FAQ's tops)
import { describe, expect, it } from 'vitest';
import { printPicture } from '@/utils/layout/heroPrints';

describe('printPicture', () => {
  it('gives each kind’s srcset narrowest first and the widest WebP, whatever its widths', () => {
    expect(printPicture('lake', { 1200: ['l-1200.avif', 'l-1200.webp'], 640: ['l-640.avif', 'l-640.webp'] })).toEqual({
      key: 'lake',
      avif: 'l-640.avif 640w, l-1200.avif 1200w',
      webp: 'l-640.webp 640w, l-1200.webp 1200w',
      src: 'l-1200.webp',
    });
    expect(printPicture('map', { 480: ['m-480.avif', 'm-480.webp'], 960: ['m-960.avif', 'm-960.webp'] })).toEqual({
      key: 'map',
      avif: 'm-480.avif 480w, m-960.avif 960w',
      webp: 'm-480.webp 480w, m-960.webp 960w',
      src: 'm-960.webp',
    });
  });
});
