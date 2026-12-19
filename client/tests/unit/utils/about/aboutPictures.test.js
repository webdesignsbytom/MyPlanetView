// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { ABOUT_HERO_SLUGS, PLANS_PHOTO, TRAVELLER_PHOTOS, aboutHeroPictures, plansPicture, travellerPicture } from '@/utils/about/aboutPictures';
import { LANDMARK_PHOTOS, LICENCES } from '@/utils/map/landmarkPhotos';

// The page shows no credit line, so only photos that need none
const FREE = ['Public domain', 'CC0'];

describe('the About page’s photos', () => {
  it('puts two prints in the hero, each a landmark photo that needs no credit', () => {
    expect(ABOUT_HERO_SLUGS).toHaveLength(2);
    for (const slug of ABOUT_HERO_SLUGS) {
      const photo = LANDMARK_PHOTOS[slug];
      expect(photo, slug).toBeTruthy();
      expect(FREE, slug).toContain(LICENCES[photo[3]][0]);
    }
    const pictures = aboutHeroPictures();
    expect(pictures.map((picture) => picture.key)).toEqual([...ABOUT_HERO_SLUGS]);
    expect(pictures[0].webp).toMatch(/neuschwanstein-640\.webp 640w, .*neuschwanstein-1200\.webp 1200w$/);
    expect(pictures[1].avif).toContain('humayuns-tomb-1200.avif 1200w');
    expect(pictures[1].src).toContain('humayuns-tomb-1200.webp');
  });

  it('gives each kind of map a photo that needs no credit, from Wikimedia Commons', () => {
    expect(Object.keys(TRAVELLER_PHOTOS)).toEqual(['solo', 'couple', 'family']);
    for (const [id, photo] of Object.entries(TRAVELLER_PHOTOS)) {
      expect(FREE, id).toContain(photo.licence);
      expect(photo.source).toMatch(/^https:\/\/commons\.wikimedia\.org\/wiki\/File:/);
      const picture = travellerPicture(id);
      expect(picture.webp).toMatch(new RegExp(`traveller-${id}-480\\.webp 480w, .*traveller-${id}-960\\.webp 960w$`));
      expect(picture.src).toContain(`traveller-${id}-960.webp`);
    }
    expect(travellerPicture('nobody')).toBeNull();
  });

  // 19 Dec 2026, the user's wish: a banner to the plans with a hiker at sunset
  it('gives the banner to the plans a photo that needs no credit, at two widths', () => {
    expect(FREE).toContain(PLANS_PHOTO.licence);
    expect(PLANS_PHOTO.source).toMatch(/^https:\/\/commons\.wikimedia\.org\/wiki\/File:/);
    const picture = plansPicture();
    expect(picture.avif).toMatch(/silver-rock-sunrise-960\.avif 960w, .*silver-rock-sunrise-1600\.avif 1600w$/);
    expect(picture.src).toContain('silver-rock-sunrise-1600.webp');
  });
});
