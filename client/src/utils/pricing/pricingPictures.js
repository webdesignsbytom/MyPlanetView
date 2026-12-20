// The Pricing page's photos (19 Dec 2026, the user's design: two prints in frames at the top, as
// the About page's, and a photo in the closing banner; 20 Dec 2026, the user's wish: three more
// prints between the gifts and what every plan includes). Plain files built into the site with the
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
import bandLeft640Avif from '@/assets/pricing/band-regensburg-640.avif';
import bandLeft640Webp from '@/assets/pricing/band-regensburg-640.webp';
import bandLeft1200Avif from '@/assets/pricing/band-regensburg-1200.avif';
import bandLeft1200Webp from '@/assets/pricing/band-regensburg-1200.webp';
import bandMiddle640Avif from '@/assets/pricing/band-las-medulas-640.avif';
import bandMiddle640Webp from '@/assets/pricing/band-las-medulas-640.webp';
import bandMiddle1200Avif from '@/assets/pricing/band-las-medulas-1200.avif';
import bandMiddle1200Webp from '@/assets/pricing/band-las-medulas-1200.webp';
import bandRight640Avif from '@/assets/pricing/band-k-gari-640.avif';
import bandRight640Webp from '@/assets/pricing/band-k-gari-640.webp';
import bandRight1200Avif from '@/assets/pricing/band-k-gari-1200.avif';
import bandRight1200Webp from '@/assets/pricing/band-k-gari-1200.webp';
import banner640Avif from '@/assets/pricing/banner-ha-long-bay-640.avif';
import banner640Webp from '@/assets/pricing/banner-ha-long-bay-640.webp';
import banner1200Avif from '@/assets/pricing/banner-ha-long-bay-1200.avif';
import banner1200Webp from '@/assets/pricing/banner-ha-long-bay-1200.webp';
import { printPicture } from '@/utils/layout/heroPrints';

/**
 * Each photo's landmark (utils/map/landmarkPhotos.js holds its licence and author) by where it
 * shows, in the page's order: the top's two prints, left then right (Trunk Bay on the right, so
 * the red postmark over its top corner is on a light sky); the three between the gifts and what
 * every plan includes (20 Dec 2026), Regensburg's old town at dusk, Las Médulas' orange rocks in
 * the middle and in front, and K'gari's beach on the right, under its red postmark, for the same
 * reason; and the closing banner.
 */
export const PRICING_PHOTO_SLUGS = Object.freeze({
  heroLeft: 'fanjingshan',
  heroRight: 'trunk-bay',
  bandLeft: 'old-town-of-regensburg',
  bandMiddle: 'las-medulas',
  bandRight: 'k-gari-fraser-island',
  banner: 'ha-long-bay',
});

// Where each shows, for the credits page
export const PRICING_PHOTO_PLACES = Object.freeze({
  heroLeft: 'The left print at the top of the page',
  heroRight: 'The right print at the top of the page',
  bandLeft: 'The left print under the gifts',
  bandMiddle: 'The middle print under the gifts',
  bandRight: 'The right print under the gifts',
  banner: 'The banner at the foot of the page',
});

const FILES = {
  heroLeft: { 640: [heroLeft640Avif, heroLeft640Webp], 1200: [heroLeft1200Avif, heroLeft1200Webp] },
  heroRight: { 640: [heroRight640Avif, heroRight640Webp], 1200: [heroRight1200Avif, heroRight1200Webp] },
  bandLeft: { 640: [bandLeft640Avif, bandLeft640Webp], 1200: [bandLeft1200Avif, bandLeft1200Webp] },
  bandMiddle: { 640: [bandMiddle640Avif, bandMiddle640Webp], 1200: [bandMiddle1200Avif, bandMiddle1200Webp] },
  bandRight: { 640: [bandRight640Avif, bandRight640Webp], 1200: [bandRight1200Avif, bandRight1200Webp] },
  banner: { 640: [banner640Avif, banner640Webp], 1200: [banner1200Avif, banner1200Webp] },
};

/** A place's photo, `{ key, avif, webp, src }` (`key` its landmark's slug), or null for a place with none. */
export const pricingPicture = (place) => (FILES[place] ? printPicture(PRICING_PHOTO_SLUGS[place], FILES[place]) : null);

/** The top's two prints, left then right. */
export const pricingHeroPictures = () => [pricingPicture('heroLeft'), pricingPicture('heroRight')];

/** The three prints under the gifts, left to right (the middle one in front). */
export const pricingBandPictures = () => [pricingPicture('bandLeft'), pricingPicture('bandMiddle'), pricingPicture('bandRight')];
