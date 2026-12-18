// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { photoLandmarkKind } from '@/utils/photos/photoLandmarkKind';

// The kind of place a photo's landmark is, for the slideshow's end card (19 Dec 2026)
describe('photoLandmarkKind', () => {
  it('names the first confirmed landmark’s kind, by its name', () => {
    expect(photoLandmarkKind({ landmarks: [{ name: 'Colosseum', confirmed: true }] })).toBe('ancient-ruins');
    expect(photoLandmarkKind({ landmarks: [{ name: 'Colosseum', confirmed: false }, { name: 'Eiffel Tower', confirmed: true }] })).toBe('tower');
  });

  it('is "landmark" for a name no kind covers, and null with no confirmed landmark', () => {
    expect(photoLandmarkKind({ landmarks: [{ name: 'Somewhere unheard of', confirmed: true }] })).toBe('landmark');
    expect(photoLandmarkKind({ landmarks: [{ name: 'Colosseum', confirmed: false }] })).toBeNull();
    expect(photoLandmarkKind({})).toBeNull();
    expect(photoLandmarkKind(null)).toBeNull();
  });
});
