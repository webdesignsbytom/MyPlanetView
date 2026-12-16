// The bucket list page's hero (16 Dec 2026, the user's design: "One day, someday", two photos
// on deckle-edged prints under a postmark, then the list's numbers and its buttons). Pure: its
// two photos and the numbers' words.
// The two photos, plain files built into the site with the page (16 Dec 2026, the user's wish:
// never fetched from the bucket), converted once from their postcard copies to AVIF and WebP at
// 640 and 1200 wide
import haLongBay640Avif from '@/assets/bucketList/ha-long-bay-640.avif';
import haLongBay640Webp from '@/assets/bucketList/ha-long-bay-640.webp';
import haLongBay1200Avif from '@/assets/bucketList/ha-long-bay-1200.avif';
import haLongBay1200Webp from '@/assets/bucketList/ha-long-bay-1200.webp';
import alhambra640Avif from '@/assets/bucketList/alhambra-640.avif';
import alhambra640Webp from '@/assets/bucketList/alhambra-640.webp';
import alhambra1200Avif from '@/assets/bucketList/alhambra-1200.avif';
import alhambra1200Webp from '@/assets/bucketList/alhambra-1200.webp';

/**
 * The hero's two photos, the first in front: picked by eye, bright and colourful, from the
 * landmark photos that need no credit (16 Dec 2026, the user's wish: no credit line in the hero,
 * leased photos will take their place), so only public domain or CC0 ones, never CC BY or BY-SA,
 * which must be credited wherever they're shown (a test checks). The same for everyone: photos
 * picked from each list came out grey and dull ("Everest base camp" found a street in Kathmandu).
 * Changing them: put the new files in src/assets/bucketList/, then change the slugs and imports.
 */
export const HERO_PHOTO_SLUGS = Object.freeze(['ha-long-bay', 'alhambra']);

const FILES = {
  'ha-long-bay': { 640: [haLongBay640Avif, haLongBay640Webp], 1200: [haLongBay1200Avif, haLongBay1200Webp] },
  alhambra: { 640: [alhambra640Avif, alhambra640Webp], 1200: [alhambra1200Avif, alhambra1200Webp] },
};

/** Each photo's `{ key, avif, webp, src }`: srcsets of its two widths, and the big WebP. */
export const heroPictures = () =>
  HERO_PHOTO_SLUGS.map((slug) => {
    const sizes = FILES[slug];
    return {
      key: slug,
      avif: `${sizes[640][0]} 640w, ${sizes[1200][0]} 1200w`,
      webp: `${sizes[640][1]} 640w, ${sizes[1200][1]} 1200w`,
      src: sizes[1200][1],
    };
  });

const word = (n, one, many) => (n === 1 ? one : many);

/**
 * The list's three numbers, each with its words in two lines as the design sets them: on the
 * list, done, still to do. `yours`: the caller writes the list ("on your list"), else "the list".
 */
export function heroStats({ items = 0, done = 0 } = {}, { yours = true } = {}) {
  const left = Math.max(0, items - done);
  return [
    { id: 'items', count: items, lines: [word(items, 'Experience', 'Experiences'), yours ? 'on your list' : 'on the list'] },
    { id: 'done', count: done, lines: ['Completed', word(done, 'adventure', 'adventures')] },
    { id: 'left', count: left, lines: ['Still to', 'explore'] },
  ];
}
