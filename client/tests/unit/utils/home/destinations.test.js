// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { HOME_HERO_PHOTOS, HOME_PLACES, LICENCES } from '@/utils/home/destinations';

// The twenty countries' places, by their three-digit codes, and Bangkok at Chinese New Year (25 Dec
// 2026, beside the title: a second for Thailand, so its id is its city)
const COUNTRY_PLACES = HOME_PLACES.filter((place) => place.id !== 'bangkok');

describe('the home page’s destinations', () => {
  it('lists twenty countries’ places, each once, and Bangkok', () => {
    expect(COUNTRY_PLACES).toHaveLength(20);
    expect(new Set(COUNTRY_PLACES.map((place) => place.id)).size).toBe(20);
    expect(new Set(COUNTRY_PLACES.map((place) => place.country)).size).toBe(20);
    expect(HOME_PLACES).toHaveLength(21);
    expect(HOME_PLACES.find((place) => place.id === 'bangkok')).toMatchObject({ country: 'Thailand', site: 'Wat Mangkon Kamalawat' });
  });

  it('gives each a three-digit country code, words, a position and a photo', () => {
    for (const place of COUNTRY_PLACES) expect(place.id).toMatch(/^\d{3}$/);
    for (const place of HOME_PLACES) {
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
