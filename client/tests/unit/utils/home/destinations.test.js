// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { HOME_HERO_PHOTOS, HOME_PLACES, LICENCES } from '@/utils/home/destinations';

describe('the home page’s destinations', () => {
  it('lists twenty places, each once', () => {
    expect(HOME_PLACES).toHaveLength(20);
    expect(new Set(HOME_PLACES.map((place) => place.id)).size).toBe(20);
    expect(new Set(HOME_PLACES.map((place) => place.country)).size).toBe(20);
  });

  it('gives each a three-digit country code, words, a position and a photo', () => {
    for (const place of HOME_PLACES) {
      expect(place.id).toMatch(/^\d{3}$/);
      expect(place.site.length, place.id).toBeGreaterThan(0);
      expect(place.detail, place.id).toMatch(/\.$/);
      const [lon, lat] = place.point;
      expect(Math.abs(lon), place.id).toBeLessThanOrEqual(180);
      expect(Math.abs(lat), place.id).toBeLessThanOrEqual(90);
      expect(place.image, place.id).toMatch(new RegExp(`${place.id}\\.jpg`));
    }
  });

  // 24 Dec 2026, the user's pick from the hero lab: Mount Fuji, Machu Picchu and Railay Beach
  it('names the three on the home page’s top, each one of the places', () => {
    expect(HOME_HERO_PHOTOS).toEqual(['392', '604', '764']);
    expect(HOME_HERO_PHOTOS.map((id) => HOME_PLACES.find((place) => place.id === id)?.site)).toEqual(['Mount Fuji', 'Machu Picchu', 'Railay Beach']);
  });

  // Every photo asks for its author and licence to be shown with it (the credits page shows them)
  it('credits each photo with an author, a licence and its page', () => {
    for (const { id, credit } of HOME_PLACES) {
      expect(credit.author.length, id).toBeGreaterThan(0);
      expect(Object.keys(LICENCES), id).toContain(credit.licence);
      expect(credit.licenceUrl, id).toBe(LICENCES[credit.licence]);
      expect(credit.source, id).toMatch(/^https:\/\/(commons\.wikimedia|en\.wikipedia)\.org\/wiki\/File:/);
    }
    expect(new Set(HOME_PLACES.map((place) => place.credit.source)).size).toBe(HOME_PLACES.length);
  });
});
