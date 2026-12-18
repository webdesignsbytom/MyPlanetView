// @vitest-environment node
// The guides' festivals with a photo, for the credits page (scripts/country-pages.mjs
// festivalPhotoCredits and its virtual module, virtual:country-festival-photos; 18 Dec 2026).
import { describe, expect, it } from 'vitest';
import festivals from 'virtual:country-festival-photos';
import { countryGuideContent, festivalPhotoCredits, publishedCountryContent } from '../../../scripts/country-pages.mjs';
import { FESTIVAL_PHOTOS } from '@/content/countries/festivalPhotos.generated';

describe('festivalPhotoCredits', () => {
  it('lists each festival with a photo on the guides given, with its guide and credit', () => {
    const credits = festivalPhotoCredits(countryGuideContent({ includeDrafts: true }));
    expect(credits.length).toBeGreaterThan(100);
    for (const credit of credits) {
      expect(FESTIVAL_PHOTOS[credit.key], credit.key).toBeTruthy();
      expect(credit.key.startsWith(`${credit.code.toLowerCase()}-`)).toBe(true);
      expect(credit.name).toBeTruthy();
      expect(credit.slug).toMatch(/^[a-z0-9-]+$/);
      expect(credit.photo).toMatchObject({ author: expect.any(String), licence: expect.any(String), file: expect.any(String) });
      expect(credit.photo.width).toBeGreaterThan(0);
    }
  });

  it('leaves out the festivals of guides the build doesn’t have', () => {
    const published = festivalPhotoCredits(publishedCountryContent());
    const slugs = new Set(publishedCountryContent().map((page) => page.slug));
    for (const credit of published) expect(slugs.has(credit.slug)).toBe(true);
    expect(festivalPhotoCredits([])).toEqual([]);
  });

  it('is what the virtual module gives (drafts too, as on the dev server)', () => {
    expect(festivals).toEqual(festivalPhotoCredits(countryGuideContent({ includeDrafts: true })));
  });
});
