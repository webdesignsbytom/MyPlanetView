// The trip page's top's photo (utils/trips/tripHeroPhoto.js; 21 Dec 2026, the user's wish: "a image
// on the right in the hero taken from the trips photo list, a random one each time")
import { describe, expect, it } from 'vitest';
import { heroPhotoChoices, pickHeroPhoto } from '@/utils/trips/tripHeroPhoto';

const photo = (id, over = {}) => ({ id, kind: 'PHOTO', hidden: false, thumbUrl: `${id}-thumb.jpg`, displayUrl: `${id}.jpg`, ...over });

describe('heroPhotoChoices', () => {
  it('keeps pictures with a copy to show, never a video or a hidden one', () => {
    const photos = [photo('a'), photo('b', { kind: 'VIDEO' }), photo('c', { hidden: true }), photo('d', { displayUrl: null, thumbUrl: null }), photo('e', { displayUrl: null })];
    expect(heroPhotoChoices(photos).map((item) => item.id)).toEqual(['a', 'e']);
    expect(heroPhotoChoices()).toEqual([]);
  });
});

describe('pickHeroPhoto', () => {
  it('picks one by the visit’s random number, the whole range covered', () => {
    const choices = ['a', 'b', 'c', 'd'].map((id) => photo(id));
    expect(pickHeroPhoto(choices, 0).id).toBe('a');
    expect(pickHeroPhoto(choices, 0.3).id).toBe('b');
    expect(pickHeroPhoto(choices, 0.99).id).toBe('d');
    // Never past the end, whatever it's given
    expect(pickHeroPhoto(choices, 1).id).toBe('d');
    expect(pickHeroPhoto([], 0.5)).toBeNull();
  });
});
