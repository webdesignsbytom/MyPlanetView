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
import train640Avif from '@/assets/about/band-train-backpack-640.avif';
import train640Webp from '@/assets/about/band-train-backpack-640.webp';
import train1200Avif from '@/assets/about/band-train-backpack-1200.avif';
import train1200Webp from '@/assets/about/band-train-backpack-1200.webp';
import beach640Avif from '@/assets/about/band-beach-sunset-640.avif';
import beach640Webp from '@/assets/about/band-beach-sunset-640.webp';
import beach1200Avif from '@/assets/about/band-beach-sunset-1200.avif';
import beach1200Webp from '@/assets/about/band-beach-sunset-1200.webp';
import boat640Avif from '@/assets/about/band-river-boat-640.avif';
import boat640Webp from '@/assets/about/band-river-boat-640.webp';
import boat1200Avif from '@/assets/about/band-river-boat-1200.avif';
import boat1200Webp from '@/assets/about/band-river-boat-1200.webp';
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
 * "Who it is for": each kind of map's photo, its licence (public domain, CC0 or Pexels', none
 * asking for a credit), where it's from, and its title and author (the credits page lists them).
 * `noCropNote` for one the credits page needn't call cropped: used uncut, or cut under a licence
 * that doesn't ask to say so (Pexels', as the challenges page's zipline).
 */
export const TRAVELLER_PHOTOS = Object.freeze({
  // 20 Dec 2026, the user's wish, in the Yellowstone hiker's place: the user's Pexels download,
  // 6952 × 4635, already 3:2, so whole
  solo: {
    files: { 480: [solo480Avif, solo480Webp], 960: [solo960Avif, solo960Webp] },
    title: 'A traveller photographing the Lower Manhattan skyline',
    author: 'Sasha Zilov',
    licence: 'Pexels License',
    source: 'https://www.pexels.com/photo/40551537/',
    noCropNote: true,
  },
  // 20 Dec 2026, the user's wish, in Christopher Burns' "Tranquility" place: the user's Pexels
  // download, 6000 × 4000, already 3:2, so whole
  couple: {
    files: { 480: [couple480Avif, couple480Webp], 960: [couple960Avif, couple960Webp] },
    title: 'A couple watching the sunset over Cappadocia',
    author: 'freestockpro',
    licence: 'Pexels License',
    source: 'https://www.pexels.com/photo/12932905/',
    noCropNote: true,
  },
  // 20 Dec 2026, the user's wish, in the Valle Grande family's place: the user's Pexels download,
  // 2400 × 1547, cut to 3:2 from the middle (about 40 px off each side)
  family: {
    files: { 480: [family480Avif, family480Webp], 960: [family960Avif, family960Webp] },
    title: 'A family in a red jeep in the forest',
    author: 'sofamuzaqi',
    licence: 'Pexels License',
    source: 'https://www.pexels.com/photo/14444007/',
    noCropNote: true,
  },
});

/** A kind of map's photo, `{ key, avif, webp, src }`, or null for one with none. */
export const travellerPicture = (id) => (TRAVELLER_PHOTOS[id] ? printPicture(id, TRAVELLER_PHOTOS[id].files) : null);

/**
 * The three prints under "How it works" (20 Dec 2026, the user's wish: the country guides' index's
 * scattered prints, "make the 3 images the same size", "use these 3 images in any order"), left to
 * right: a traveller stowing her backpack on a train, a couple on a beach at sunset (in the middle,
 * on top) and a family in a boat on a river. The user's Pexels downloads, each cut to 3:2 from the
 * middle (the train's and the boat's already 3:2, the beach's 16:9); Pexels' licence asks for no
 * credit, nor to say a photo was cut. The credits page lists them.
 */
export const ABOUT_BAND_PHOTOS = Object.freeze([
  Object.freeze({
    key: 'train-backpack',
    files: { 640: [train640Avif, train640Webp], 1200: [train1200Avif, train1200Webp] },
    title: 'A traveller stowing her backpack on a train',
    author: 'Ketut Subiyanto',
    licence: 'Pexels License',
    source: 'https://www.pexels.com/photo/4907167/',
  }),
  Object.freeze({
    key: 'beach-sunset',
    files: { 640: [beach640Avif, beach640Webp], 1200: [beach1200Avif, beach1200Webp] },
    title: 'A couple on a beach at sunset',
    author: 'asadphoto',
    licence: 'Pexels License',
    source: 'https://www.pexels.com/photo/34260949/',
  }),
  Object.freeze({
    key: 'river-boat',
    files: { 640: [boat640Avif, boat640Webp], 1200: [boat1200Avif, boat1200Webp] },
    title: 'A family in a boat on a river',
    author: 'helen1',
    licence: 'Pexels License',
    source: 'https://www.pexels.com/photo/11158623/',
  }),
]);

/** The three prints under "How it works", `{ key, avif, webp, src }` each, left first. */
export const aboutBandPictures = () => ABOUT_BAND_PHOTOS.map((photo) => printPicture(photo.key, photo.files));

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
