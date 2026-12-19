// @vitest-environment node
// Vs mode's top (19 Dec 2026): two photos of friends travelling, needing no credit line
import { describe, expect, it } from 'vitest';
import { VS_HERO_PHOTOS, vsHeroPictures } from '@/utils/vs/vsHeroPictures';

describe('Vs mode’s hero photos', () => {
  it('are two, each public domain or CC0 from Wikimedia Commons, with its title and author for the credits page', () => {
    expect(Object.keys(VS_HERO_PHOTOS)).toEqual(['friends-ridge', 'friends-sunset']);
    for (const [key, photo] of Object.entries(VS_HERO_PHOTOS)) {
      expect(['Public domain', 'CC0'], key).toContain(photo.licence);
      expect(photo.title, key).toBeTruthy();
      expect(photo.author, key).toBeTruthy();
      expect(photo.source, key).toMatch(/^https:\/\/commons\.wikimedia\.org\/wiki\/File:/);
    }
  });

  it('gives each print its copies, narrowest first, left then right', () => {
    const [left, right] = vsHeroPictures();
    expect(left.key).toBe('friends-ridge');
    expect(left.avif).toMatch(/friends-ridge-640\.avif 640w, .*friends-ridge-1200\.avif 1200w$/);
    expect(left.webp).toMatch(/friends-ridge-640\.webp 640w, .*friends-ridge-1200\.webp 1200w$/);
    expect(right.src).toContain('friends-sunset-1200.webp');
  });
});
