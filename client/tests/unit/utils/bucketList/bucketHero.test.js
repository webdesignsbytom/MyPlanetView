// The bucket list page's hero (src/utils/bucketList/bucketHero.js; 16 Dec 2026, the user's
// design): its two photos and the numbers' words.
import { describe, expect, it } from 'vitest';
import { HERO_PHOTOS, heroPictures, heroStats } from '@/utils/bucketList/bucketHero';

describe('the hero’s photos', () => {
  // The user's wish: no credit line in the hero. Since 20 Dec 2026 the user's Pixabay downloads,
  // whose licence asks for none, and Machu Picchu (CC BY-SA 4.0, the user's pick), credited on the
  // credits page only, the user's choice; any other photo here must need no credit
  it('are three photos, each with its own credit for the credits page, only Machu Picchu’s asking for one', () => {
    expect(HERO_PHOTOS).toHaveLength(3);
    for (const photo of HERO_PHOTOS) {
      if (photo.key !== 'machu-picchu') expect(['Public domain', 'CC0', 'Pixabay Content License'], photo.key).toContain(photo.licence);
      expect(photo.title, photo.key).toBeTruthy();
      expect(photo.author, photo.key).toBeTruthy();
      expect(photo.source, photo.key).toMatch(/^https:\/\/(pixabay\.com\/photos\/[a-z]+-\d+\/|commons\.wikimedia\.org\/wiki\/File:.+)$/);
    }
    expect(HERO_PHOTOS.map((photo) => [photo.author, photo.licence, photo.source])).toEqual([
      ['nmn1329', 'Pixabay Content License', 'https://pixabay.com/photos/tandem-2717507/'],
      ['pixel-mixer', 'Pixabay Content License', 'https://pixabay.com/photos/tiger-1975790/'],
      ['Draceane', 'CC BY-SA 4.0', 'https://commons.wikimedia.org/wiki/File:Machu_Picchu,_2023_(012).jpg'],
    ]);
    // A licence the credits page has no page for carries its own
    expect(HERO_PHOTOS[2].licenceUrl).toBe('https://creativecommons.org/licenses/by-sa/4.0');
  });

  // 16 Dec 2026, the user's wish: built into the site with the page, never from the bucket.
  // 20 Dec 2026, the user's wish: the skydive in front, the tiger in the middle (the big one on
  // the right) between the two blue ones
  it('are built into the site, 640 and 1200 wide, in that order (the first in front)', () => {
    const pictures = heroPictures();
    expect(pictures.map((p) => p.key)).toEqual(['tandem-skydive', 'tiger-in-snow', 'machu-picchu']);
    for (const [i, { key }] of HERO_PHOTOS.entries()) {
      const { avif, webp, src } = pictures[i];
      expect(avif).toMatch(new RegExp(`assets/bucketList/${key}-640\\.avif 640w, .*assets/bucketList/${key}-1200\\.avif 1200w$`));
      expect(webp).toMatch(new RegExp(`assets/bucketList/${key}-640\\.webp 640w, .*assets/bucketList/${key}-1200\\.webp 1200w$`));
      expect(src).toMatch(new RegExp(`assets/bucketList/${key}-1200\\.webp$`));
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
