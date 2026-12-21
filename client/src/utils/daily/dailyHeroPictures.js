// The daily landmark's top (21 Dec 2026, the user's wish: "a hero similar to" Vs mode's "but with 3
// smaller images on each side of the text. with pictures of landmarks in them"): six landmark
// photos on prints, three either side of the words, plain files built into the site with the page,
// never fetched from the bucket, cut from their postcard copies (assets/media/postcardPhotos/,
// already 3:2) and saved as AVIF (4:2:0) and WebP at 480 and 800 wide (src/assets/daily/CREDITS.txt).
// Each is the landmark's own photo from Wikimedia Commons (utils/map/landmarkPhotos.js holds its
// author and licence): Humayun's Tomb and Uluru public domain or CC0; the Sydney Opera House, the
// Taj Mahal, Angkor Wat and Itsukushima Shrine (the same day, the user's choice, in Big Ben's, the
// Great Wall's, the Alhambra's and the Citadelle Laferrière's places) CC BY-SA, credited on the
// credits page only, as the guides' index's Giza and Paharpur are (the user's choice: no credit
// line on the page; a test checks the licences). None shown on another page's top or band. Pure.
import sydney480Avif from '@/assets/daily/sydney-opera-house-480.avif';
import sydney480Webp from '@/assets/daily/sydney-opera-house-480.webp';
import sydney800Avif from '@/assets/daily/sydney-opera-house-800.avif';
import sydney800Webp from '@/assets/daily/sydney-opera-house-800.webp';
import taj480Avif from '@/assets/daily/taj-mahal-480.avif';
import taj480Webp from '@/assets/daily/taj-mahal-480.webp';
import taj800Avif from '@/assets/daily/taj-mahal-800.avif';
import taj800Webp from '@/assets/daily/taj-mahal-800.webp';
import humayun480Avif from '@/assets/daily/humayun-s-tomb-480.avif';
import humayun480Webp from '@/assets/daily/humayun-s-tomb-480.webp';
import humayun800Avif from '@/assets/daily/humayun-s-tomb-800.avif';
import humayun800Webp from '@/assets/daily/humayun-s-tomb-800.webp';
import angkor480Avif from '@/assets/daily/angkor-wat-480.avif';
import angkor480Webp from '@/assets/daily/angkor-wat-480.webp';
import angkor800Avif from '@/assets/daily/angkor-wat-800.avif';
import angkor800Webp from '@/assets/daily/angkor-wat-800.webp';
import uluru480Avif from '@/assets/daily/uluru-kata-tjuta-national-park-480.avif';
import uluru480Webp from '@/assets/daily/uluru-kata-tjuta-national-park-480.webp';
import uluru800Avif from '@/assets/daily/uluru-kata-tjuta-national-park-800.avif';
import uluru800Webp from '@/assets/daily/uluru-kata-tjuta-national-park-800.webp';
import itsukushima480Avif from '@/assets/daily/itsukushima-shrine-480.avif';
import itsukushima480Webp from '@/assets/daily/itsukushima-shrine-480.webp';
import itsukushima800Avif from '@/assets/daily/itsukushima-shrine-800.avif';
import itsukushima800Webp from '@/assets/daily/itsukushima-shrine-800.webp';
import { printPicture } from '@/utils/layout/heroPrints';

/**
 * The six prints' landmarks, the left side's three from the top, then the right side's: the Sydney
 * Opera House, the Taj Mahal and Humayun's Tomb; Angkor Wat, Uluru and Itsukushima Shrine's gate
 * (21 Dec 2026, the user's choice). On a phone the Taj Mahal is in the middle and Humayun's Tomb
 * is left out (components/common/PrintsHero.jsx PHONE_FIVE).
 */
export const DAILY_HERO_SLUGS = Object.freeze([
  'sydney-opera-house',
  'taj-mahal',
  'humayun-s-tomb',
  'angkor-wat',
  'uluru-kata-tjuta-national-park',
  'itsukushima-shrine',
]);

const FILES = {
  'sydney-opera-house': { 480: [sydney480Avif, sydney480Webp], 800: [sydney800Avif, sydney800Webp] },
  'taj-mahal': { 480: [taj480Avif, taj480Webp], 800: [taj800Avif, taj800Webp] },
  'humayun-s-tomb': { 480: [humayun480Avif, humayun480Webp], 800: [humayun800Avif, humayun800Webp] },
  'angkor-wat': { 480: [angkor480Avif, angkor480Webp], 800: [angkor800Avif, angkor800Webp] },
  'uluru-kata-tjuta-national-park': { 480: [uluru480Avif, uluru480Webp], 800: [uluru800Avif, uluru800Webp] },
  'itsukushima-shrine': { 480: [itsukushima480Avif, itsukushima480Webp], 800: [itsukushima800Avif, itsukushima800Webp] },
};

/** Each print's `{ key, avif, webp, src }` (`key` its landmark's slug), the left side's three first. */
export const dailyHeroPictures = () => DAILY_HERO_SLUGS.map((slug) => printPicture(slug, FILES[slug]));

/**
 * The top's words: the kicker, the title ("The daily landmark game" since 21 Dec 2026, the user's
 * wish; "The daily landmark" before) and the lines under it (the title card's subtitle until then).
 */
export const DAILY_HERO_WORDS = Object.freeze({
  kicker: 'My Planet View · Game',
  title: 'The daily landmark game',
  lines: ['One landmark a day, drawn as a little 3D model.', 'Guess which country it’s in, in six tries,', 'then share your squares with your friends.'],
});
