// The bucket list page's hero (16 Dec 2026, the user's design: "Your next adventure", two photos
// on deckle-edged prints under a postmark, then the list's numbers and its buttons). Pure: its
// two photos and the numbers' words.
import { mediaUrlFrom } from '@/utils/media/mediaUrl';

/**
 * The hero's two photos, the first in front: picked by eye, bright and colourful, from the
 * landmark photos that need no credit (16 Dec 2026, the user's wish: no credit line in the hero,
 * leased photos will take their place), so only public domain or CC0 ones, never CC BY or BY-SA,
 * which must be credited wherever they're shown (a test checks). The same for everyone: photos
 * picked from each list came out grey and dull ("Everest base camp" found a street in Kathmandu).
 * Each is its postcard copy, 1200 wide, in the public bucket's postcardPhotos/.
 */
export const HERO_PHOTO_SLUGS = Object.freeze(['ha-long-bay', 'alhambra']);

export const heroPictures = () =>
  HERO_PHOTO_SLUGS.map((slug) => ({ key: slug, src: mediaUrlFrom({ objectKey: `postcardPhotos/${slug}-1200.webp` }) }));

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
