// @vitest-environment node
// The passport page's top (19 Dec 2026): three landmark prints that need no credit line
import { describe, expect, it } from 'vitest';
import { PASSPORT_HERO_SLUGS, PASSPORT_HERO_WORDS, passportHeroPictures } from '@/utils/passport/passportHero';
import { LANDMARK_PHOTOS, LICENCES } from '@/utils/map/landmarkPhotos';

describe('the passport page’s hero', () => {
  it('shows three landmark photos that need no credit, the Eiffel Tower in front', () => {
    expect(PASSPORT_HERO_SLUGS).toEqual(['eiffel-tower', 'nubian-monuments-abu-simbel', 'seville-cathedral-and-alcazar']);
    for (const slug of PASSPORT_HERO_SLUGS) {
      const photo = LANDMARK_PHOTOS[slug];
      expect(photo, slug).toBeTruthy();
      expect(['Public domain', 'CC0'], slug).toContain(LICENCES[photo[3]][0]);
    }
  });

  it('gives each print its copies, narrowest first', () => {
    const [front, back, left] = passportHeroPictures();
    expect(front.key).toBe('eiffel-tower');
    expect(front.avif).toMatch(/eiffel-tower-640\.avif 640w, .*eiffel-tower-1200\.avif 1200w$/);
    expect(back.src).toContain('abu-simbel-1200.webp');
    expect(left.key).toBe('seville-cathedral-and-alcazar');
    expect(left.avif).toMatch(/seville-640\.avif 640w, .*seville-1200\.avif 1200w$/);
  });

  it('says what the passport is in one sentence, one line that wraps', () => {
    expect(PASSPORT_HERO_WORDS.lines).toEqual(['A page for every country, in the order it was first visited, with a stamp for every landmark in the photos.']);
  });
});
