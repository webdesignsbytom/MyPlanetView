// The guides' own share pictures (audit 2, 22 Dec 2026, E2): 1200 × 630 JPEGs of their travel
// posters in client/public/brand/, made by images/src/tools/guide-share-pictures.mjs for every
// published guide and month page (tests/unit/utils/seo/sharePictures.test.js checks they're all
// there). Every other page shares brand/og-default.jpg (components/utils/HelmetItem.jsx).
import { CompanyName, FULL_BUSINESS_URL } from '@/utils/constants/constants';

// The picture every page shares unless it has its own, and what it shows
export const DEFAULT_SHARE_PICTURE = `${FULL_BUSINESS_URL}/brand/og-default.jpg`;
export const DEFAULT_SHARE_PICTURE_ALT = `The ${CompanyName} logo: a round gold passport office stamp with a globe, on navy`;

// A guide's own picture is made from its country's poster. A guide whose country has none
// (29 Dec 2026, the user's rule: posters only from the adventure-posters folder, so a few have
// none yet) shares the default picture. `withPoster`: utils/map/posterData.js hasPoster(code).
export const countrySharePicture = (slug, withPoster) => (withPoster ? `${FULL_BUSINESS_URL}/brand/countries/${slug}.jpg` : DEFAULT_SHARE_PICTURE);
export const monthSharePicture = (slug) => `${FULL_BUSINESS_URL}/brand/months/${slug}.jpg`;

// What the guides' and month pages' pictures show (the generator's own description of them)
export const countrySharePictureAlt = (name, withPoster) => (withPoster ? `Travel poster of ${name}` : DEFAULT_SHARE_PICTURE_ALT);
export const monthSharePictureAlt = (month) => `Travel posters of three countries at their best in ${month}`;

// Every share picture in client/public/brand/ is a 1200 × 630 JPEG (og-default.jpg, and the guides'
// and month pages' own, which the test above measures), so it's sent with its size, and Facebook
// draws it on a page's first share, not only once it has fetched it (the SEO review of 26 Dec
// 2026, section 2.2). A picture from anywhere else is sent without one.
export const SHARE_PICTURE_SIZE = Object.freeze({ width: 1200, height: 630 });
export const sharePictureSize = (url) =>
  url.startsWith(`${FULL_BUSINESS_URL}/brand/`) && /\.jpe?g$/i.test(url) ? SHARE_PICTURE_SIZE : null;
