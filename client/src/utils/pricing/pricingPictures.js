// The Pricing page's photos (19 Dec 2026, the user's design: two prints in frames at the top, as
// the About page's, and a photo in the closing banner). Plain files built into the site with the
// page, never fetched from the bucket. Every one public domain or CC0, so the page needs no credit
// line (src/assets/pricing/CREDITS.txt; a test checks the licences, and the credits page lists them).
import heroLeft640Avif from '@/assets/pricing/hero-fanjingshan-640.avif';
import heroLeft640Webp from '@/assets/pricing/hero-fanjingshan-640.webp';
import heroLeft1200Avif from '@/assets/pricing/hero-fanjingshan-1200.avif';
import heroLeft1200Webp from '@/assets/pricing/hero-fanjingshan-1200.webp';
import heroRight640Avif from '@/assets/pricing/hero-trunk-bay-640.avif';
import heroRight640Webp from '@/assets/pricing/hero-trunk-bay-640.webp';
import heroRight1200Avif from '@/assets/pricing/hero-trunk-bay-1200.avif';
import heroRight1200Webp from '@/assets/pricing/hero-trunk-bay-1200.webp';
import banner640Avif from '@/assets/pricing/banner-ha-long-bay-640.avif';
import banner640Webp from '@/assets/pricing/banner-ha-long-bay-640.webp';
import banner1200Avif from '@/assets/pricing/banner-ha-long-bay-1200.avif';
import banner1200Webp from '@/assets/pricing/banner-ha-long-bay-1200.webp';
import { printPicture } from '@/utils/layout/heroPrints';

/**
 * Each photo's landmark (utils/map/landmarkPhotos.js holds its licence and author) by where it
 * shows: the top's two prints, left then right (Trunk Bay on the right, so the red postmark over
 * its top corner is on a light sky), and the closing banner.
 */
export const PRICING_PHOTO_SLUGS = Object.freeze({
  heroLeft: 'fanjingshan',
  heroRight: 'trunk-bay',
  banner: 'ha-long-bay',
});

// Where each shows, for the credits page
export const PRICING_PHOTO_PLACES = Object.freeze({
  heroLeft: 'The left print at the top of the page',
  heroRight: 'The right print at the top of the page',
  banner: 'The banner at the foot of the page',
});

const FILES = {
  heroLeft: { 640: [heroLeft640Avif, heroLeft640Webp], 1200: [heroLeft1200Avif, heroLeft1200Webp] },
  heroRight: { 640: [heroRight640Avif, heroRight640Webp], 1200: [heroRight1200Avif, heroRight1200Webp] },
  banner: { 640: [banner640Avif, banner640Webp], 1200: [banner1200Avif, banner1200Webp] },
};

/** A place's photo, `{ key, avif, webp, src }` (`key` its landmark's slug), or null for a place with none. */
export const pricingPicture = (place) => (FILES[place] ? printPicture(PRICING_PHOTO_SLUGS[place], FILES[place]) : null);

/** The top's two prints, left then right. */
export const pricingHeroPictures = () => [pricingPicture('heroLeft'), pricingPicture('heroRight')];
