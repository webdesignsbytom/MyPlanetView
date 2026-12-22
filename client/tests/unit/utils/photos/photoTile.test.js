// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { PHOTO_CHOSEN_RING, PHOTO_FRAME, PHOTO_TILE_FRAMED, PHOTO_TILE_PLAIN, photoGridGap, photoTileLook } from '@/utils/photos/photoTile';

// 21 Dec 2026, the user's wish: "The border for all photos is white"
describe('the photo frame', () => {
  it('is white, never cream, gold or brown', () => {
    expect(PHOTO_FRAME.split(' ')).toEqual(['border-photo-white', 'bg-photo-white']);
    expect(PHOTO_FRAME).not.toMatch(/cream|gold|brown|paper/);
  });

  it('marks a chosen photo with a white ring outside the frame, never gold or yellow', () => {
    expect(PHOTO_CHOSEN_RING.split(' ')).toEqual(['ring-[3px]', 'ring-photo-white']);
    expect(PHOTO_CHOSEN_RING).not.toContain('border');
    expect(PHOTO_CHOSEN_RING).not.toMatch(/gold|yellow|cream/);
  });
});

// 16 Dec 2026, the user's wish: a country's ticket shows its photos with no frame
describe('photoTileLook', () => {
  it('frames a tile in white, or leaves the photo alone', () => {
    expect(photoTileLook(false)).toBe(PHOTO_TILE_FRAMED);
    expect(PHOTO_TILE_FRAMED.split(' ')).toEqual(['border-4', 'border-photo-white', 'bg-photo-white']);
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
