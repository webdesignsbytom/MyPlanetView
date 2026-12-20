// The About page's photos (17 Dec 2026, the user's design): the hero's two prints and the three
// "Who it is for" cards. Plain files built into the site with the page, never fetched from the
// bucket. Every one public domain, CC0 or Pixabay's licence (none asks for a credit), so the page
// needs no credit line (credits in src/assets/about/CREDITS.txt; a test checks the licences).
import sunset640Avif from '@/assets/vs/friends-sunset-640.avif';
import sunset640Webp from '@/assets/vs/friends-sunset-640.webp';
import sunset1200Avif from '@/assets/vs/friends-sunset-1200.avif';
import sunset1200Webp from '@/assets/vs/friends-sunset-1200.webp';
import mountainRiver640Avif from '@/assets/about/mountain-river-640.avif';
import mountainRiver640Webp from '@/assets/about/mountain-river-640.webp';
import mountainRiver1200Avif from '@/assets/about/mountain-river-1200.avif';
import mountainRiver1200Webp from '@/assets/about/mountain-river-1200.webp';
import solo480Avif from '@/assets/about/traveller-solo-480.avif';
import solo480Webp from '@/assets/about/traveller-solo-480.webp';
import solo960Avif from '@/assets/about/traveller-solo-960.avif';
import solo960Webp from '@/assets/about/traveller-solo-960.webp';
import couple480Avif from '@/assets/about/traveller-couple-480.avif';
import couple480Webp from '@/assets/about/traveller-couple-480.webp';
import couple960Avif from '@/assets/about/traveller-couple-960.avif';
import couple960Webp from '@/assets/about/traveller-couple-960.webp';
import family480Avif from '@/assets/about/traveller-family-480.avif';
import family480Webp from '@/assets/about/traveller-family-480.webp';
import family960Avif from '@/assets/about/traveller-family-960.avif';
import family960Webp from '@/assets/about/traveller-family-960.webp';
import airport960Avif from '@/assets/about/airport-departures-960.avif';
import airport960Webp from '@/assets/about/airport-departures-960.webp';
import airport1600Avif from '@/assets/about/airport-departures-1600.avif';
import airport1600Webp from '@/assets/about/airport-departures-1600.webp';
import { printPicture } from '@/utils/layout/heroPrints';

/**
 * The hero's two prints, left then right, each `{ key, files }` with its credit (20 Dec 2026, the
 * user's wishes, in Neuschwanstein's and Humayun's Tomb's places): friends cheering at an orange
 * sunset (Vs mode's photo, its very files, so a visitor's browser fetches it once for both pages;
 * CC0) and a traveller, arms out, above a turquoise river in a mountain valley (Pixabay's, the
 * user's download, 2500 × 1666, already 3:2; its licence asks for no credit). The user's design
 * had the Colosseum and the Taj Mahal, whose photos are CC BY-SA and need a credit.
 */
export const ABOUT_HERO_PHOTOS = Object.freeze([
  Object.freeze({
    key: 'friends-sunset',
    files: { 640: [sunset640Avif, sunset640Webp], 1200: [sunset1200Avif, sunset1200Webp] },
    title: 'Orange sunset celebration',
    author: 'Levi Guzman',
    licence: 'CC0',
    source: 'https://commons.wikimedia.org/wiki/File:Orange_sunset_celebration_(Unsplash).jpg',
  }),
  Object.freeze({
    key: 'mountain-river',
    files: { 640: [mountainRiver640Avif, mountainRiver640Webp], 1200: [mountainRiver1200Avif, mountainRiver1200Webp] },
    title: 'Traveller above a mountain river',
    author: 'SOFCOR',
    licence: 'Pixabay Content License',
    source: 'https://pixabay.com/photos/nature-outdoors-travel-exploration-2990060/',
  }),
]);

/** The hero's two prints, `{ key, avif, webp, src }` each, left first. */
export const aboutHeroPictures = () => ABOUT_HERO_PHOTOS.map((photo) => printPicture(photo.key, photo.files));

/**
 * "Who it is for": each kind of map's photo, its licence (public domain or CC0 only), where it's
 * from, and its title and author (the credits page lists them). People seen from behind, as
 * they're on a page selling the site.
 */
export const TRAVELLER_PHOTOS = Object.freeze({
  solo: {
    files: { 480: [solo480Avif, solo480Webp], 960: [solo960Avif, solo960Webp] },
    title: 'A hiker over the Soda Butte Creek and the Lamar River',
    author: 'Yellowstone National Park',
    licence: 'Public domain',
    source: 'https://commons.wikimedia.org/wiki/File:Hiker_overlooking_the_Soda_Butte_Creek_and_Lamar_River_confluence_with_map_(42282681931).jpg',
  },
  couple: {
    files: { 480: [couple480Avif, couple480Webp], 960: [couple960Avif, couple960Webp] },
    title: 'Tranquility',
    author: 'Christopher Burns',
    licence: 'CC0',
    source: 'https://commons.wikimedia.org/wiki/File:Tranquility_(Unsplash).jpg',
  },
  family: {
    files: { 480: [family480Avif, family480Webp], 960: [family960Avif, family960Webp] },
    title: 'A family on the Valle Grande Exploration Trail',
    author: 'National Park Service',
    licence: 'Public domain',
    source: 'https://commons.wikimedia.org/wiki/File:A_family_hiking_the_Valle_Grande_Exploration_Trail._(bfe9b26e-72db-4183-b1cb-547da6ae276a).JPG',
  },
});

/** A kind of map's photo, `{ key, avif, webp, src }`, or null for one with none. */
export const travellerPicture = (id) => (TRAVELLER_PHOTOS[id] ? printPicture(id, TRAVELLER_PHOTOS[id].files) : null);

/**
 * The banner to the plans (19 Dec 2026, the user's wish: "a cta to the pricing page that looks
 * cool like this start your map example"; since 20 Dec 2026, the user's wish, "a travelling image
 * not a image of someone somewhere else", a traveller at an airport's departure boards in place of
 * a hiker at sunrise on Silver Rock): Pixabay's, the user's download, 1920 × 1280, kept whole (3:2),
 * the advertiser's wording on the big screen and its small lit badge under it covered by the
 * plain screen and bar round them.
 */
export const PLANS_PHOTO = Object.freeze({
  files: { 960: [airport960Avif, airport960Webp], 1600: [airport1600Avif, airport1600Webp] },
  title: 'Woman checking airport flight board',
  author: 'JESHOOTS-com',
  licence: 'Pixabay Content License',
  source: 'https://pixabay.com/photos/airport-woman-flight-boarding-2373727/',
});

/** The banner's photo, `{ key, avif, webp, src }`. */
export const plansPicture = () => printPicture('airport-departures', PLANS_PHOTO.files);
