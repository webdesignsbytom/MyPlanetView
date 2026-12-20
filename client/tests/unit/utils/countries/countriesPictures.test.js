// @vitest-environment node
import { describe, expect, it } from 'vitest';
import * as countriesPictures from '@/utils/countries/countriesPictures';
import { LANDMARK_PHOTOS, LICENCES } from '@/utils/map/landmarkPhotos';

// A print's licence and author: its own credit's, else its landmark photo's
const { COUNTRIES_HERO_SLUGS, COUNTRIES_OWN_PHOTOS, countriesHeroPictures } = countriesPictures;

const licenceOf = (slug) => COUNTRIES_OWN_PHOTOS[slug]?.licence ?? LICENCES[LANDMARK_PHOTOS[slug][3]][0];
const authorOf = (slug) => COUNTRIES_OWN_PHOTOS[slug]?.author ?? LANDMARK_PHOTOS[slug][2];

describe('the guides’ index photos', () => {
  // The page has no credit line: the credits page credits each. The three prints the user picked
  // on 20 Dec 2026: Giza (the home page's globe card's photo) and Paharpur, each CC BY-SA 4.0, and
  // Tokyo, the user's Pixabay download, whose licence asks for no credit
  it('are the picked prints’ own licences', () => {
    const picked = {
      'pyramids-of-giza': ['KennyOMG', 'CC BY-SA 4.0'],
      'paharpur-buddhist-vihara': ['Abdulmominbd', 'CC BY-SA 4.0'],
      'tokyo-taxi': ['jlb1988', 'Pixabay Content License'],
    };
    Object.entries(picked).forEach(([slug, [author, licence]]) => {
      expect(licenceOf(slug)).toBe(licence);
      expect(authorOf(slug)).toBe(author);
    });
    expect(Object.keys(COUNTRIES_OWN_PHOTOS)).toEqual(['tokyo-taxi']);
    expect(COUNTRIES_OWN_PHOTOS['tokyo-taxi'].source).toBe('https://pixabay.com/photos/tokyo-1849173/');
  });

  // The banner is every banner back to the map's since 20 Dec 2026 (the user's wish: a photo of a
  // map, utils/layout/backToMapPhoto.js), so no photo of the index's own (Nahanni before)
  it('give the header three prints, each at 640 and 1200 wide, and the banner none', () => {
    // 19 Dec 2026, the user's wish: "3 images"; Giza, Paharpur and Tokyo in Big Ben's, Paraty's and
    // Ayutthaya's places (20 Dec 2026, the user's wishes)
    expect(COUNTRIES_HERO_SLUGS).toEqual(['pyramids-of-giza', 'paharpur-buddhist-vihara', 'tokyo-taxi']);
    const pictures = countriesHeroPictures();
    expect(pictures.map((picture) => picture.key)).toEqual(COUNTRIES_HERO_SLUGS);
    expect(Object.keys(countriesPictures).filter((name) => /banner/i.test(name))).toEqual([]);
    pictures.forEach((picture) => {
      expect(picture.avif).toMatch(/\.avif 640w, .+\.avif 1200w$/);
      expect(picture.webp).toMatch(/\.webp 640w, .+\.webp 1200w$/);
      expect(picture.src).toMatch(/-1200\.webp$/);
    });
  });
});
