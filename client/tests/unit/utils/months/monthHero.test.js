// A month page's top (utils/months/monthHero.js; 21 Dec 2026, the user's wishes: "these pages need
// a hero like on the faq page", then "put more stamps in the hero")
import { describe, expect, it } from 'vitest';
import { MONTH_HERO_PRINTS, MONTH_HERO_STAMPS, monthHeroChoices, monthHeroPictures, monthHeroStamps } from '@/utils/months/monthHero';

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
