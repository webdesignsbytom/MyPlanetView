// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { PRICING_PHOTO_PLACES, PRICING_PHOTO_SLUGS, pricingBandPictures, pricingHeroPictures, pricingPicture } from '@/utils/pricing/pricingPictures';
import { LANDMARK_PHOTOS, LICENCES } from '@/utils/map/landmarkPhotos';

// The page shows no credit line, so only photos that need none
const FREE = ['Public domain', 'CC0'];

describe('the Pricing page’s photos', () => {
  it('are landmark photos that need no credit, each with where it shows', () => {
    expect(Object.keys(PRICING_PHOTO_SLUGS)).toEqual(['heroLeft', 'heroRight', 'bandLeft', 'bandMiddle', 'bandRight', 'banner']);
    // 19 Dec 2026, the user's wish: Cradle Mountain is never to be used on the site again
    expect(Object.values(PRICING_PHOTO_SLUGS)).not.toContain('tasmanian-wilderness');
    for (const [place, slug] of Object.entries(PRICING_PHOTO_SLUGS)) {
      const photo = LANDMARK_PHOTOS[slug];
      expect(photo, slug).toBeTruthy();
      expect(FREE, slug).toContain(LICENCES[photo[3]][0]);
      expect(PRICING_PHOTO_PLACES[place], place).toBeTruthy();
    }
  });

  it('gives each place its copies, narrowest first; the top’s two prints left then right', () => {
    expect(pricingHeroPictures().map((picture) => picture.key)).toEqual(['fanjingshan', 'trunk-bay']);
    expect(pricingPicture('heroLeft').avif).toMatch(/hero-fanjingshan-640\.avif 640w, .*hero-fanjingshan-1200\.avif 1200w$/);
    expect(pricingPicture('heroRight').src).toContain('hero-trunk-bay-1200.webp');
    expect(pricingPicture('banner').src).toContain('banner-ha-long-bay-1200.webp');
    // The three under the gifts, left to right (20 Dec 2026, the user's wish), the middle one warm
    expect(pricingBandPictures().map((picture) => picture.key)).toEqual(['old-town-of-regensburg', 'las-medulas', 'k-gari-fraser-island']);
    expect(pricingPicture('bandMiddle').avif).toMatch(/band-las-medulas-640\.avif 640w, .*band-las-medulas-1200\.avif 1200w$/);
    expect(pricingPicture('bandRight').src).toContain('band-k-gari-1200.webp');
    // The plans' tickets have no photos (19 Dec 2026)
    expect(pricingPicture('REGULAR')).toBeNull();
  });
});
