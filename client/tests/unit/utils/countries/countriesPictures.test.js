// @vitest-environment node
import { describe, expect, it } from 'vitest';
import {
  COUNTRIES_BANNER_SLUG,
  COUNTRIES_HERO_SLUGS,
  countriesBannerPicture,
  countriesHeroPictures,
} from '@/utils/countries/countriesPictures';
import { LANDMARK_PHOTOS, LICENCES } from '@/utils/map/landmarkPhotos';

const licenceOf = (slug) => LICENCES[LANDMARK_PHOTOS[slug][3]][0];

describe('the guides’ index photos', () => {
  // The page has no credit line: only photos that need none (the credits page lists them)
  it('are public domain or CC0, every one', () => {
    [...COUNTRIES_HERO_SLUGS, COUNTRIES_BANNER_SLUG].forEach((slug) => expect(licenceOf(slug)).toMatch(/^(Public domain|CC0)$/));
  });

  it('give the header three prints and the banner one, each at 640 and 1200 wide', () => {
    // 19 Dec 2026, the user's wish: "3 images": Europe, South America and Asia
    expect(COUNTRIES_HERO_SLUGS).toEqual(['westminster-palace-and-abbey', 'paraty-and-ilha-grande', 'historic-city-of-ayutthaya']);
    const pictures = [...countriesHeroPictures(), countriesBannerPicture()];
    expect(pictures.map((picture) => picture.key)).toEqual([...COUNTRIES_HERO_SLUGS, COUNTRIES_BANNER_SLUG]);
    pictures.forEach((picture) => {
      expect(picture.avif).toMatch(/\.avif 640w, .+\.avif 1200w$/);
      expect(picture.webp).toMatch(/\.webp 640w, .+\.webp 1200w$/);
      expect(picture.src).toMatch(/-1200\.webp$/);
    });
  });
});
