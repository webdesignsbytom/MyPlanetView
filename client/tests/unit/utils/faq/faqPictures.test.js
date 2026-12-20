// The FAQ page's pictures (src/utils/faq/faqPictures.js; 17 Dec 2026, the user's design)
import { describe, expect, it } from 'vitest';
import * as faqPictures from '@/utils/faq/faqPictures';

const { FAQ_HERO_KEYS, faqHeroPictures } = faqPictures;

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

// 20 Dec 2026, the user's wish: the banner is every banner back to the map's, with a photo of a map
// (utils/layout/backToMapPhoto.js); the FAQ keeps no photo of its own for it
it('has no banner photo of its own', () => {
  expect(Object.keys(faqPictures).filter((name) => /banner/i.test(name))).toEqual([]);
});
