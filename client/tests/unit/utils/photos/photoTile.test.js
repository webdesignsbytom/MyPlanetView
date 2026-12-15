// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { PHOTO_TILE_FRAMED, PHOTO_TILE_PLAIN, photoTileLook } from '@/utils/photos/photoTile';

// 16 Dec 2026, the user's wish: a country's ticket shows its photos with no cream frame
describe('photoTileLook', () => {
  it('frames a tile in cream, or leaves the photo alone', () => {
    expect(photoTileLook(false)).toBe(PHOTO_TILE_FRAMED);
    expect(PHOTO_TILE_FRAMED).toContain('border-poster-cream');
    expect(photoTileLook(true)).toBe(PHOTO_TILE_PLAIN);
    expect(PHOTO_TILE_PLAIN).not.toContain('border');
    expect(PHOTO_TILE_PLAIN).not.toContain('bg-poster-cream');
  });
});
