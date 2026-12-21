// @vitest-environment node
// The daily landmark's top (21 Dec 2026, the user's wish: "3 smaller images on each side of the
// text. with pictures of landmarks in them"): six landmark prints that need no credit line
import { describe, expect, it } from 'vitest';
import { DAILY_HERO_SLUGS, DAILY_HERO_WORDS, dailyHeroPictures } from '@/utils/daily/dailyHeroPictures';
import { LANDMARK_PHOTOS, LICENCES } from '@/utils/map/landmarkPhotos';
import { PASSPORT_HERO_SLUGS } from '@/utils/passport/passportHero';
import { COUNTRIES_HERO_SLUGS } from '@/utils/countries/countriesPictures';
import { CHALLENGES_HERO_SLUGS } from '@/utils/challenges/challengePictures';
import { PRICING_PHOTO_SLUGS } from '@/utils/pricing/pricingPictures';

describe('the daily landmark’s hero', () => {
  it('shows six landmark photos, three a side, that need no credit', () => {
    expect(DAILY_HERO_SLUGS).toEqual([
      'westminster-palace-and-abbey',
      'great-wall-of-china-badaling',
      'humayun-s-tomb',
      'alhambra',
      'uluru-kata-tjuta-national-park',
      'citadelle-laferriere',
    ]);
    for (const slug of DAILY_HERO_SLUGS) {
      const photo = LANDMARK_PHOTOS[slug];
      expect(photo, slug).toBeTruthy();
      expect(['Public domain', 'CC0'], slug).toContain(LICENCES[photo[3]][0]);
    }
  });

  // The user's rule (21 Dec 2026): a page's photo is never another page's
  it('uses no landmark another page’s top already shows', () => {
    const elsewhere = new Set([...PASSPORT_HERO_SLUGS, ...COUNTRIES_HERO_SLUGS, ...CHALLENGES_HERO_SLUGS, ...Object.values(PRICING_PHOTO_SLUGS)]);
    for (const slug of DAILY_HERO_SLUGS) expect(elsewhere.has(slug), slug).toBe(false);
  });

  it('gives each print its two copies, narrowest first', () => {
    const pictures = dailyHeroPictures();
    expect(pictures.map((picture) => picture.key)).toEqual(DAILY_HERO_SLUGS);
    expect(pictures[0].avif).toMatch(/westminster-palace-and-abbey-480\.avif 480w, .*westminster-palace-and-abbey-800\.avif 800w$/);
    expect(pictures[3].webp).toMatch(/alhambra-480\.webp 480w, .*alhambra-800\.webp 800w$/);
    expect(pictures[5].src).toContain('citadelle-laferriere-800.webp');
  });

  it('keeps the page’s title and says what the game is', () => {
    expect(DAILY_HERO_WORDS.title).toBe('The daily landmark');
    expect(DAILY_HERO_WORDS.lines.join(' ')).toBe(
      'One landmark a day, drawn as a little 3D model. Guess which country it’s in, in six tries, then share your squares with your friends.',
    );
  });
});
