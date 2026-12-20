// The bucket list page's hero (16 Dec 2026, the user's design: "One day, someday", two photos
// on deckle-edged prints under a postmark, then the list's numbers and its buttons; a third photo,
// 20 Dec 2026). Pure: its three photos and the numbers' words.
// The photos, plain files built into the site with the page (16 Dec 2026, the user's wish:
// never fetched from the bucket), converted once from the user's downloads (Machu Picchu from
// Wikimedia Commons' 1920 px copy) to AVIF and WebP at 640 and 1200 wide, each 3:2
import skydive640Avif from '@/assets/bucketList/tandem-skydive-640.avif';
import skydive640Webp from '@/assets/bucketList/tandem-skydive-640.webp';
import skydive1200Avif from '@/assets/bucketList/tandem-skydive-1200.avif';
import skydive1200Webp from '@/assets/bucketList/tandem-skydive-1200.webp';
import tiger640Avif from '@/assets/bucketList/tiger-in-snow-640.avif';
import tiger640Webp from '@/assets/bucketList/tiger-in-snow-640.webp';
import tiger1200Avif from '@/assets/bucketList/tiger-in-snow-1200.avif';
import tiger1200Webp from '@/assets/bucketList/tiger-in-snow-1200.webp';
import machuPicchu640Avif from '@/assets/bucketList/machu-picchu-640.avif';
import machuPicchu640Webp from '@/assets/bucketList/machu-picchu-640.webp';
import machuPicchu1200Avif from '@/assets/bucketList/machu-picchu-1200.avif';
import machuPicchu1200Webp from '@/assets/bucketList/machu-picchu-1200.webp';
import { printPicture } from '@/utils/layout/heroPrints';

const PIXABAY = 'Pixabay Content License';

/**
 * The hero's three photos, the first in front (20 Dec 2026, the user's wishes: "replace the 3
 * bucket list images with these ... have the tiger in the middle to break up the blues"): a
 * tandem skydive over the coast in front, low; a tiger in the snow, the biggest, on the right; and
 * Machu Picchu at the top left (the same day, the user's wish: "a green thing", in the dolphins'
 * place). Each `{ key, files, title, author, licence, source }`, `licenceUrl` where the credits
 * page knows none, `cropped` when cut from its frame. No credit line in the hero (16 Dec 2026, the
 * user's wish): the skydive and the tiger are the user's Pixabay downloads, whose licence asks for
 * none; Machu Picchu (Draceane's, the landmark's own photo) is CC BY-SA 4.0, credited on the credits
 * page only, the user's choice (20 Dec 2026), as the country guides' index credits its Giza and
 * Paharpur prints. Any other photo here needs no credit (a test checks). Changing them: put the new
 * files in src/assets/bucketList/, then change this list.
 */
export const HERO_PHOTOS = Object.freeze([
  Object.freeze({
    key: 'tandem-skydive',
    files: { 640: [skydive640Avif, skydive640Webp], 1200: [skydive1200Avif, skydive1200Webp] },
    title: 'A tandem skydive over the coast',
    author: 'nmn1329',
    licence: PIXABAY,
    source: 'https://pixabay.com/photos/tandem-2717507/',
  }),
  Object.freeze({
    key: 'tiger-in-snow',
    files: { 640: [tiger640Avif, tiger640Webp], 1200: [tiger1200Avif, tiger1200Webp] },
    title: 'A tiger in the snow',
    author: 'pixel-mixer',
    licence: PIXABAY,
    source: 'https://pixabay.com/photos/tiger-1975790/',
  }),
  Object.freeze({
    key: 'machu-picchu',
    files: { 640: [machuPicchu640Avif, machuPicchu640Webp], 1200: [machuPicchu1200Avif, machuPicchu1200Webp] },
    title: 'Machu Picchu',
    author: 'Draceane',
    licence: 'CC BY-SA 4.0',
    licenceUrl: 'https://creativecommons.org/licenses/by-sa/4.0',
    source: 'https://commons.wikimedia.org/wiki/File:Machu_Picchu,_2023_(012).jpg',
  }),
]);

/** Each photo's `{ key, avif, webp, src }`: srcsets of its two widths, and the big WebP. */
export const heroPictures = () => HERO_PHOTOS.map((photo) => printPicture(photo.key, photo.files));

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
