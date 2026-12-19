// The About page's photos (17 Dec 2026, the user's design): the hero's two prints and the three
// "Who it is for" cards. Plain files built into the site with the page, never fetched from the
// bucket. Every one public domain or CC0, so the page needs no credit line (credits in
// src/assets/about/CREDITS.txt; a test checks the licences).
import neuschwanstein640Avif from '@/assets/about/neuschwanstein-640.avif';
import neuschwanstein640Webp from '@/assets/about/neuschwanstein-640.webp';
import neuschwanstein1200Avif from '@/assets/about/neuschwanstein-1200.avif';
import neuschwanstein1200Webp from '@/assets/about/neuschwanstein-1200.webp';
import humayunsTomb640Avif from '@/assets/about/humayuns-tomb-640.avif';
import humayunsTomb640Webp from '@/assets/about/humayuns-tomb-640.webp';
import humayunsTomb1200Avif from '@/assets/about/humayuns-tomb-1200.avif';
import humayunsTomb1200Webp from '@/assets/about/humayuns-tomb-1200.webp';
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
import silverRock960Avif from '@/assets/about/silver-rock-sunrise-960.avif';
import silverRock960Webp from '@/assets/about/silver-rock-sunrise-960.webp';
import silverRock1600Avif from '@/assets/about/silver-rock-sunrise-1600.avif';
import silverRock1600Webp from '@/assets/about/silver-rock-sunrise-1600.webp';
import { printPicture } from '@/utils/layout/heroPrints';

/**
 * The hero's two prints, left then right, by their landmark photos' slugs (utils/map/landmarkPhotos.js
 * holds each one's licence: CC0): Neuschwanstein and Humayun's Tomb, picked by eye (the user's
 * design had the Colosseum and the Taj Mahal, whose photos are CC BY-SA and need a credit).
 */
export const ABOUT_HERO_SLUGS = Object.freeze(['palaces-of-ludwig-ii-neuschwanstein', 'humayun-s-tomb']);

const HERO_FILES = {
  'palaces-of-ludwig-ii-neuschwanstein': { 640: [neuschwanstein640Avif, neuschwanstein640Webp], 1200: [neuschwanstein1200Avif, neuschwanstein1200Webp] },
  'humayun-s-tomb': { 640: [humayunsTomb640Avif, humayunsTomb640Webp], 1200: [humayunsTomb1200Avif, humayunsTomb1200Webp] },
};

/** The hero's two prints, `{ key, avif, webp, src }` each, left first. */
export const aboutHeroPictures = () => ABOUT_HERO_SLUGS.map((slug) => printPicture(slug, HERO_FILES[slug]));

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
 * cool like this start your map example", a hiker on a peak at sunset): a man seen from behind on
 * Silver Rock at sunrise, Mount Hood over the fog. Cut to 2:1 from the photo's top 27% down, so
 * he stands in its middle.
 */
export const PLANS_PHOTO = Object.freeze({
  files: { 960: [silverRock960Avif, silverRock960Webp], 1600: [silverRock1600Avif, silverRock1600Webp] },
  title: 'Watching a Silver Rock sunrise',
  author: 'Tim Bogdanov',
  licence: 'CC0',
  source: 'https://commons.wikimedia.org/wiki/File:Watching_a_Silver_Rock_Sunrise_(Unsplash).jpg',
});

/** The banner's photo, `{ key, avif, webp, src }`. */
export const plansPicture = () => printPicture('silver-rock-sunrise', PLANS_PHOTO.files);
