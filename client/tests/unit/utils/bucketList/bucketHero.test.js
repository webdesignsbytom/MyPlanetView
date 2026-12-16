// The bucket list page's hero (src/utils/bucketList/bucketHero.js; 16 Dec 2026, the user's
// design): its two photos and the numbers' words.
import { describe, expect, it } from 'vitest';
import { HERO_PHOTO_SLUGS, heroPictures, heroStats } from '@/utils/bucketList/bucketHero';
import { LANDMARK_PHOTOS, LICENCES } from '@/utils/map/landmarkPhotos';
import { POSTCARD_PHOTOS } from '@/utils/postcards/postcardPhotos';

describe('the hero’s photos', () => {
  // The user's wish: no credit line in the hero. CC BY and BY-SA photos must be credited wherever
  // they're shown, so only public domain or CC0 ones may go there.
  it('are two photos that need no credit, each with its big postcard copy', () => {
    expect(HERO_PHOTO_SLUGS).toHaveLength(2);
    for (const slug of HERO_PHOTO_SLUGS) {
      const [licence] = LICENCES[LANDMARK_PHOTOS[slug][3]];
      expect(['Public domain', 'CC0'], slug).toContain(licence);
      expect(POSTCARD_PHOTOS[slug], slug).toBeTruthy();
    }
  });

  // 16 Dec 2026, the user's wish: built into the site with the page, never from the bucket
  it('are built into the site, 640 and 1200 wide, in that order (the first in front)', () => {
    const pictures = heroPictures();
    expect(pictures.map((p) => p.key)).toEqual(['ha-long-bay', 'alhambra']);
    for (const [i, slug] of HERO_PHOTO_SLUGS.entries()) {
      const { avif, webp, src } = pictures[i];
      expect(avif).toMatch(new RegExp(`assets/bucketList/${slug}-640\\.avif 640w, .*assets/bucketList/${slug}-1200\\.avif 1200w$`));
      expect(webp).toMatch(new RegExp(`assets/bucketList/${slug}-640\\.webp 640w, .*assets/bucketList/${slug}-1200\\.webp 1200w$`));
      expect(src).toMatch(new RegExp(`assets/bucketList/${slug}-1200\\.webp$`));
      expect([avif, webp, src].join(' ')).not.toMatch(/postcardPhotos|local-media/);
    }
  });
});

describe('heroStats', () => {
  it('gives the list’s three numbers, each in two lines', () => {
    expect(heroStats({ items: 9, done: 5 })).toEqual([
      { id: 'items', count: 9, lines: ['Experiences', 'on your list'] },
      { id: 'done', count: 5, lines: ['Completed', 'adventures'] },
      { id: 'left', count: 4, lines: ['Still to', 'explore'] },
    ]);
  });

  it('says one in the singular, and “the list” to someone who can’t write it', () => {
    const [items, done, left] = heroStats({ items: 1, done: 1 }, { yours: false });
    expect(items.lines).toEqual(['Experience', 'on the list']);
    expect(done.lines).toEqual(['Completed', 'adventure']);
    expect(left.count).toBe(0);
  });

  it('counts nothing for an empty or missing list, never below none still to do', () => {
    expect(heroStats().map((s) => s.count)).toEqual([0, 0, 0]);
    expect(heroStats({ items: 2, done: 3 })[2].count).toBe(0);
  });
});
