// The FAQ page's pictures (src/utils/faq/faqPictures.js; 17 Dec 2026, the user's design)
import { describe, expect, it } from 'vitest';
import { FAQ_BANNER_SLUG, FAQ_HERO_KEYS, faqBannerPicture, faqHeroPictures } from '@/utils/faq/faqPictures';
import { LANDMARK_PHOTOS, LICENCES } from '@/utils/map/landmarkPhotos';
import { POSTCARD_PHOTOS } from '@/utils/postcards/postcardPhotos';

describe('the hero’s prints', () => {
  // The user's wish: "3 images ... photos of the website"; a fourth, 19 Dec 2026: "4 photos with
  // another one taken from the map page"
  it('are the four pictures of the site, front first, built into the site at 480 and 960 wide', () => {
    expect(FAQ_HERO_KEYS).toEqual(['world-map', 'passport', 'country-map', 'whole-world']);
    const pictures = faqHeroPictures();
    expect(pictures.map((p) => p.key)).toEqual(FAQ_HERO_KEYS);
    for (const { key, avif, webp, src } of pictures) {
      expect(avif).toMatch(new RegExp(`assets/faq/${key}-480\\.avif 480w, .*assets/faq/${key}-960\\.avif 960w$`));
      expect(webp).toMatch(new RegExp(`assets/faq/${key}-480\\.webp 480w, .*assets/faq/${key}-960\\.webp 960w$`));
      expect(src).toMatch(new RegExp(`assets/faq/${key}-960\\.webp$`));
    }
  });
});

describe('the banner’s photo', () => {
  // The page shows no credit line: CC BY and BY-SA photos must be credited wherever they're
  // shown, so only public domain or CC0 ones may go there
  it('needs no credit, and is built into the site from its postcard copy', () => {
    const [licence] = LICENCES[LANDMARK_PHOTOS[FAQ_BANNER_SLUG][3]];
    expect(['Public domain', 'CC0']).toContain(licence);
    expect(POSTCARD_PHOTOS[FAQ_BANNER_SLUG]).toBeTruthy();
    const { key, avif, webp, src } = faqBannerPicture();
    expect(key).toBe(FAQ_BANNER_SLUG);
    expect(avif).toMatch(/assets\/faq\/papahanaumokuakea-640\.avif 640w, .*assets\/faq\/papahanaumokuakea-1200\.avif 1200w$/);
    expect(webp).toMatch(/assets\/faq\/papahanaumokuakea-640\.webp 640w, .*assets\/faq\/papahanaumokuakea-1200\.webp 1200w$/);
    expect(src).toMatch(/assets\/faq\/papahanaumokuakea-1200\.webp$/);
    // 19 Dec 2026, the user's wish: Cradle Mountain is never to be used on the site again
    expect(FAQ_BANNER_SLUG).not.toBe('tasmanian-wilderness');
    expect([avif, webp, src].join(' ')).not.toMatch(/postcardPhotos|local-media/);
  });
});
