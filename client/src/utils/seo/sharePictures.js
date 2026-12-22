// The guides' own share pictures (audit 2, 22 Dec 2026, E2): 1200 × 630 JPEGs of their travel
// posters in client/public/brand/, made by images/src/tools/guide-share-pictures.mjs for every
// published guide and month page (tests/unit/utils/seo/sharePictures.test.js checks they're all
// there). Every other page shares brand/og-default.jpg (components/utils/HelmetItem.jsx).
import { FULL_BUSINESS_URL } from '@/utils/constants/constants';

export const countrySharePicture = (slug) => `${FULL_BUSINESS_URL}/brand/countries/${slug}.jpg`;
export const monthSharePicture = (slug) => `${FULL_BUSINESS_URL}/brand/months/${slug}.jpg`;
