// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { HOME_PLACES, LICENCES } from '@/utils/home/destinations';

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

  it('has a smaller card photo for the three the page opens with only', () => {
    const withCards = HOME_PLACES.filter((place) => place.cardImage).map((place) => place.id);
    expect(withCards.sort()).toEqual(['036', '392', '764']);
    for (const id of withCards) {
      expect(HOME_PLACES.find((place) => place.id === id).cardImage).toMatch(new RegExp(`${id}-card\\.webp`));
    }
  });

  // Every photo asks for its author and licence to be shown with it (29 Nov 2026: under the photo
  // when it's opened on the home page)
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
