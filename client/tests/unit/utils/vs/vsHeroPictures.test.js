// @vitest-environment node
// Vs mode's top (19 Dec 2026): friends on a green ridge and, since 21 Dec 2026 (the user's wish),
// gold, silver and bronze medals, needing no credit line
import { describe, expect, it } from 'vitest';
import { VS_GROUP_HERO_PHOTOS, VS_HERO_PHOTOS, vsGroupHeroPictures, vsHeroPictures } from '@/utils/vs/vsHeroPictures';

describe('Vs mode’s hero photos', () => {
  it('are two, each CC0 from Wikimedia Commons or Pexels’, with its title and author for the credits page', () => {
    expect(Object.keys(VS_HERO_PHOTOS)).toEqual(['friends-ridge', 'medals']);
    for (const [key, photo] of Object.entries(VS_HERO_PHOTOS)) {
      expect(['Public domain', 'CC0', 'Pexels License'], key).toContain(photo.licence);
      expect(photo.title, key).toBeTruthy();
      expect(photo.author, key).toBeTruthy();
      expect(photo.source, key).toMatch(/^https:\/\/(commons\.wikimedia\.org\/wiki\/File:|www\.pexels\.com\/photo\/)/);
    }
    expect(VS_HERO_PHOTOS.medals).toMatchObject({ author: 'DS stories', licence: 'Pexels License', source: 'https://www.pexels.com/photo/7267538/' });
  });

  it('gives each print its copies, narrowest first, left then right', () => {
    const [left, right] = vsHeroPictures();
    expect(left.key).toBe('friends-ridge');
    expect(left.avif).toMatch(/friends-ridge-640\.avif 640w, .*friends-ridge-1200\.avif 1200w$/);
    expect(left.webp).toMatch(/friends-ridge-640\.webp 640w, .*friends-ridge-1200\.webp 1200w$/);
    expect(right.key).toBe('medals');
    expect(right.avif).toMatch(/medals-640\.avif 640w, .*medals-1200\.avif 1200w$/);
    expect(right.src).toContain('medals-1200.webp');
  });
});

// A comparison's own page (21 Dec 2026, the user: "you cant use these images we already use them on
// pages"): two photos of its own
describe('a comparison’s hero photos', () => {
  it('are two of its own, CC0 from Wikimedia Commons, none of Vs mode’s', () => {
    expect(Object.keys(VS_GROUP_HERO_PHOTOS)).toEqual(['hikers-peak', 'friends-trail']);
    for (const [key, photo] of Object.entries(VS_GROUP_HERO_PHOTOS)) {
      expect(photo.licence, key).toBe('CC0');
      expect(photo.author, key).toBeTruthy();
      expect(photo.source, key).toMatch(/^https:\/\/commons\.wikimedia\.org\/wiki\/File:/);
    }
    const own = vsGroupHeroPictures();
    expect(own.map((picture) => picture.key)).toEqual(['hikers-peak', 'friends-trail']);
    expect(own[0].avif).toMatch(/hikers-peak-640\.avif 640w, .*hikers-peak-1200\.avif 1200w$/);
    expect(own[1].src).toContain('friends-trail-1200.webp');
    const vsPage = new Set(vsHeroPictures().map((picture) => picture.src));
    for (const picture of own) expect(vsPage.has(picture.src)).toBe(false);
  });
});
