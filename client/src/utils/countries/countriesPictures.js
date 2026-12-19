// The country guides' index photos (/countries; 19 Dec 2026, the user's wish: "match the cool new
// style"): the Pyramids of Giza, the Paharpur Buddhist Vihara and a taxi in Tokyo at night (20 Dec
// 2026, the user's wishes, in Big Ben's, Paraty's and Ayutthaya's places), as the header's three
// prints (19 Dec 2026, the user's wish: "3 images ... all at different angles"), and Virginia Falls
// in Nahanni on the closing banner. Plain files built into the site with the page, never fetched
// from the bucket, converted once to AVIF (4:2:0) and WebP at 640 and 1200 wide: Paharpur and
// Nahanni from their postcard copies (assets/media/postcardPhotos/<slug>-1200.webp), Giza from
// Commons' 3840-wide copy of its panorama, cut to 3:2 round the pyramids, Tokyo from the user's
// Pixabay download (1920 × 1280, already 3:2). Giza is KennyOMG's (the photo the home page's globe
// card credits) and Paharpur Abdulmominbd's, both CC BY-SA 4.0; Tokyo jlb1988's under Pixabay's
// licence, which asks for no credit; Nahanni is public domain. A test checks each licence. The
// page has no credit line: the credits page credits each, Giza, Paharpur and Nahanni by their
// landmark photos' slugs (utils/map/landmarkPhotos.js), Tokyo by its own (COUNTRIES_OWN_PHOTOS).
import giza640Avif from '@/assets/countries/giza-640.avif';
import giza640Webp from '@/assets/countries/giza-640.webp';
import giza1200Avif from '@/assets/countries/giza-1200.avif';
import giza1200Webp from '@/assets/countries/giza-1200.webp';
import paharpur640Avif from '@/assets/countries/paharpur-640.avif';
import paharpur640Webp from '@/assets/countries/paharpur-640.webp';
import paharpur1200Avif from '@/assets/countries/paharpur-1200.avif';
import paharpur1200Webp from '@/assets/countries/paharpur-1200.webp';
import tokyo640Avif from '@/assets/countries/tokyo-taxi-640.avif';
import tokyo640Webp from '@/assets/countries/tokyo-taxi-640.webp';
import tokyo1200Avif from '@/assets/countries/tokyo-taxi-1200.avif';
import tokyo1200Webp from '@/assets/countries/tokyo-taxi-1200.webp';
import nahanni640Avif from '@/assets/countries/nahanni-640.avif';
import nahanni640Webp from '@/assets/countries/nahanni-640.webp';
import nahanni1200Avif from '@/assets/countries/nahanni-1200.avif';
import nahanni1200Webp from '@/assets/countries/nahanni-1200.webp';
import { printPicture } from '@/utils/layout/heroPrints';

/**
 * The header's three prints, left to right (the middle one in front): each by its landmark photo's
 * slug, or by a key of its own where its photo is no landmark's (COUNTRIES_OWN_PHOTOS).
 */
export const COUNTRIES_HERO_SLUGS = Object.freeze(['pyramids-of-giza', 'paharpur-buddhist-vihara', 'tokyo-taxi']);
/** The prints whose photo is no landmark's, each with its own credit (the credits page's): key → { title, author, licence, source }. */
export const COUNTRIES_OWN_PHOTOS = Object.freeze({
  'tokyo-taxi': Object.freeze({
    title: 'A taxi in Tokyo at night',
    author: 'jlb1988',
    licence: 'Pixabay Content License',
    source: 'https://pixabay.com/photos/tokyo-1849173/',
  }),
});
/** The closing banner's photo, by its landmark photo's slug. */
export const COUNTRIES_BANNER_SLUG = 'nahanni-national-park';

const FILES = {
  'pyramids-of-giza': { 640: [giza640Avif, giza640Webp], 1200: [giza1200Avif, giza1200Webp] },
  'paharpur-buddhist-vihara': { 640: [paharpur640Avif, paharpur640Webp], 1200: [paharpur1200Avif, paharpur1200Webp] },
  'tokyo-taxi': { 640: [tokyo640Avif, tokyo640Webp], 1200: [tokyo1200Avif, tokyo1200Webp] },
  'nahanni-national-park': { 640: [nahanni640Avif, nahanni640Webp], 1200: [nahanni1200Avif, nahanni1200Webp] },
};

/** The header's three prints, `{ key, avif, webp, src }` each, left first. */
export const countriesHeroPictures = () => COUNTRIES_HERO_SLUGS.map((slug) => printPicture(slug, FILES[slug]));

/** The closing banner's photo, as CallToAction's `picture` takes it. */
export const countriesBannerPicture = () => printPicture(COUNTRIES_BANNER_SLUG, FILES[COUNTRIES_BANNER_SLUG]);
