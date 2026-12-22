import { describe, expect, it } from 'vitest';
import { GLOBE_TEXTURES, globeRadius, globeTextureFor } from '@/utils/home/globeTexture';

// Audit 2 (22 Dec 2026), P1: the home globe's picture, as big as it's drawn and no bigger
describe('globeTexture', () => {
  const [small, large] = GLOBE_TEXTURES;

  it('has two WebP copies, powers of two wide, the small one first', () => {
    expect(GLOBE_TEXTURES.map((texture) => texture.width)).toEqual([1024, 2048]);
    for (const { src } of GLOBE_TEXTURES) expect(src).toMatch(/earth-\d{4}\.webp/);
  });

  it('measures the radius as utils/home/planet.js draws it', () => {
    // The pixel ratio capped at 1.45, and at 1250 canvas pixels across
    expect(globeRadius({ width: 1000, height: 600, pixelRatio: 3 })).toBeCloseTo(600 * 1.25 * 0.47);
    expect(globeRadius({ width: 400, height: 900, pixelRatio: 1 })).toBeCloseTo(400 * 0.62);
    expect(globeRadius({ width: 0, height: 0 })).toBe(0);
  });

  it('loads the small copy while it is sharp enough, the large one past that', () => {
    // 2π × 204 ≈ 1,285 canvas pixels round: the small copy's pixel covers 1.25
    expect(globeTextureFor({ width: 400, height: 300, pixelRatio: 1.45 })).toBe(small.src);
    // 2π × 294 ≈ 1,846: 1.8 a pixel, so the large copy
    expect(globeTextureFor({ width: 1400, height: 700, pixelRatio: 2 })).toBe(large.src);
    // However big the screen, never more than the large copy
    expect(globeTextureFor({ width: 3840, height: 2160, pixelRatio: 2 })).toBe(large.src);
  });

  it('takes the small copy before the stage has a size', () => {
    expect(globeTextureFor({ width: 0, height: 0, pixelRatio: undefined })).toBe(small.src);
  });
});
