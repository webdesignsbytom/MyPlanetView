// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { PHOTO_TILE_FRAMED, PHOTO_TILE_PLAIN, photoGridGap, photoTileLook } from '@/utils/photos/photoTile';

// 16 Dec 2026, the user's wish: a country's ticket shows its photos with no cream frame
describe('photoTileLook', () => {
  it('frames a tile in cream, or leaves the photo alone', () => {
    expect(photoTileLook(false)).toBe(PHOTO_TILE_FRAMED);
    expect(PHOTO_TILE_FRAMED).toContain('border-poster-cream');
    expect(photoTileLook(true)).toBe(PHOTO_TILE_PLAIN);
    expect(PHOTO_TILE_PLAIN).not.toContain('border');
    expect(PHOTO_TILE_PLAIN).not.toContain('bg-poster-cream');
  });

  // 18 Dec 2026, the user's wish: plain tiles touch, so a focused one sits over its neighbours
  it('raises a focused plain tile over the ones touching it', () => {
    expect(PHOTO_TILE_PLAIN).toContain('focus-visible:z-10');
  });
});

describe('photoGridGap', () => {
  it('leaves no gap between plain tiles, and a little between framed prints', () => {
    expect(photoGridGap(true)).toBe('gap-0');
    expect(photoGridGap(false)).toBe('gap-2');
  });
});
