// A month page's top (utils/months/monthHero.js; 21 Dec 2026, the user's wishes: "these pages need
// a hero like on the faq page", then "put more stamps in the hero")
import { describe, expect, it } from 'vitest';
import { MONTH_HERO_PRINTS, MONTH_HERO_STAMPS, MONTH_STAMP_SPOTS, monthHeroChoices, monthHeroPictures, monthHeroStamps, monthStampLayout } from '@/utils/months/monthHero';

const photo = { width: 480, height: 320, author: 'A. Person', licence: 'CC BY 4.0', licenceUrl: 'https://x', file: 'A photo.jpg' };
const pick = (code, { festival = false, landmark = true } = {}) => ({
  code,
  festivals: festival ? [{ name: `${code} fest`, when: 'May', key: `${code.toLowerCase()}-fest`, photo }] : [{ name: `${code} quiet`, when: 'May' }],
  ...(landmark ? { landmark: { slug: `${code.toLowerCase()}-landmark`, name: `${code} landmark`, photo } } : {}),
});

describe('monthHeroChoices', () => {
  it('puts one festival in front, the landmarks behind it, one per country', () => {
    const best = [pick('AT', { festival: true }), pick('ES', { festival: true }), pick('FR'), pick('IT')];
    const choices = monthHeroChoices(best, 1);
    expect(choices.map(({ kind, code }) => [kind, code])).toEqual([
      ['festival', 'AT'],
      ['landmark', 'ES'],
      ['landmark', 'FR'],
    ]);
    expect(choices).toHaveLength(MONTH_HERO_PRINTS);
  });

  it('starts from a place that moves with the month, so the months open on different countries', () => {
    const best = [pick('AT', { festival: true }), pick('ES', { festival: true }), pick('FR'), pick('IT')];
    // March (3): from the third country, round to the first
    expect(monthHeroChoices(best, 3).map(({ kind, code }) => [kind, code])).toEqual([
      ['festival', 'AT'],
      ['landmark', 'FR'],
      ['landmark', 'IT'],
    ]);
    expect(monthHeroChoices(best, 2)[0]).toMatchObject({ kind: 'festival', code: 'ES' });
  });

  it('fills up with travel posters when the guides have too few photos', () => {
    const choices = monthHeroChoices([pick('FR', { landmark: false }), pick('IT', { landmark: false }), pick('ES')], 1);
    expect(choices.map(({ kind, code }) => [kind, code])).toEqual([
      ['landmark', 'ES'],
      ['poster', 'FR'],
      ['poster', 'IT'],
    ]);
  });

  it('has nothing for a month with no countries', () => {
    expect(monthHeroChoices([], 6)).toEqual([]);
  });
});

describe('monthHeroPictures', () => {
  it('gives each its files as PrintsHero takes them, from the guides’ own folders', () => {
    const [front, back] = monthHeroPictures([pick('AT', { festival: true }), pick('ES')], 1);
    expect(front.key).toBe('festival-at-fest');
    expect(front.avif).toMatch(/festivalPhotos\/at-fest-480\.avif$/);
    expect(front.webp).toMatch(/festivalPhotos\/at-fest-480\.webp$/);
    expect(front.src).toBe(front.webp);
    expect(back.key).toBe('landmark-es-landmark');
    expect(back.avif).toMatch(/landmarkPhotos\/es-landmark-480\.avif$/);
  });
});

describe('monthHeroStamps', () => {
  it('takes the countries with a stamp, from the month’s place, at most four', () => {
    const best = ['AT', 'ES', 'XX', 'FR', 'IT', 'JP'].map((code) => ({ code }));
    const hasStamp = (code) => code !== 'XX';
    expect(monthHeroStamps(best, 1, hasStamp)).toEqual(['AT', 'ES', 'FR', 'IT']);
    expect(monthHeroStamps(best, 5, hasStamp)).toEqual(['IT', 'JP', 'AT', 'ES']);
    expect(monthHeroStamps(best, 1, hasStamp)).toHaveLength(MONTH_HERO_STAMPS);
    expect(monthHeroStamps([], 3, hasStamp)).toEqual([]);
  });
});

// 23 Dec 2026, the user's wish: the daily landmark's mix of stamps on every page's prints, with no
// pattern from page to page
describe('monthStampLayout', () => {
  const stamps = new Map([
    ['FR', { code: 'FR', shape: 'hexagon', place: 'PARIS' }],
    ['DE', { code: 'DE', shape: 'hexagon', place: 'BERLIN' }],
    ['JP', { code: 'JP', shape: 'oval', place: 'TOKYO' }],
    ['CN', { code: 'CN', shape: 'oval', place: 'BEIJING' }],
  ]);

  it('never draws one shape twice on a top', () => {
    const layout = monthStampLayout(['FR', 'DE', 'JP', 'CN'], 4, stamps);
    expect(layout.map((one) => one.code)).toEqual(['FR', 'DE', 'JP', 'CN']);
    expect(new Set(layout.map((one) => one.stamp.shape)).size).toBe(4);
    // The first keeps its own; the stamp data is otherwise the country's
    expect(layout[0].stamp).toBe(stamps.get('FR'));
    expect(layout[1].stamp.place).toBe('BERLIN');
  });

  it('starts each month at its own spot and ink, tilts odd and even months apart, the same every time', () => {
    const april = monthStampLayout(['FR'], 4, stamps)[0];
    const may = monthStampLayout(['FR'], 5, stamps)[0];
    expect(april.place).not.toBe(may.place);
    expect(monthStampLayout(['FR'], 4, stamps)).toEqual(monthStampLayout(['FR'], 4, stamps));
    const firstSpot = (month) => monthStampLayout(['FR', 'DE', 'JP', 'CN'], month, stamps).find((one) => one.place === MONTH_STAMP_SPOTS[0].place);
    expect(firstSpot(1).rotate).toBe(-firstSpot(2).rotate);
    for (const one of MONTH_STAMP_SPOTS) expect(one.place).toMatch(/w-\[\d+%\]/);
  });

  it('puts no two stamps side by side in one ink, the shared one on opposite corners', () => {
    for (let month = 1; month <= 12; month += 1) {
      const layout = monthStampLayout(['FR', 'DE', 'JP', 'CN'], month, stamps);
      const bySpot = new Map(layout.map((one) => [MONTH_STAMP_SPOTS.findIndex((spot) => spot.place === one.place), one.ink]));
      expect(bySpot.get(0)).toBe(bySpot.get(3));
      expect(new Set([bySpot.get(0), bySpot.get(1), bySpot.get(2)]).size).toBe(3);
    }
  });

  it('leaves out a country with no stamp', () => {
    expect(monthStampLayout(['XX', 'JP'], 1, stamps).map((one) => one.code)).toEqual(['JP']);
  });
});
