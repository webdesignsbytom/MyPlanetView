// Travel offers' rules (docs/API.md, "Travel offers"), as the server checks them
// (server/src/utils/offers.js and services/offers.js; change both together): the kinds and
// placements, the key, the link and its placeholders, the picture, one offer as it's
// imported or changed, and whether an offer is showing now. Pure.
// The admin page uses them to check its form and to word an import's problems.
import { serverText } from '@/utils/regex/regex';

export const OFFER_KINDS = Object.freeze(['HOTEL', 'TOUR', 'FLIGHT', 'ESIM', 'INSURANCE', 'LUGGAGE', 'CAR_HIRE', 'OTHER', 'PRINTS']);
export const OFFER_PLACEMENTS = Object.freeze(['GALLERY', 'SLIDESHOW', 'COUNTRY_PAGE', 'TRAVEL_DESK', 'PRINT']);
export const OFFER_KEY_PATTERN = /^[a-z0-9][a-z0-9-]{1,63}$/;
export const OFFER_LIMITS = Object.freeze({
  partner: 60,
  title: 80,
  blurb: 200,
  url: 2000,
  imageKey: 200,
  weight: Object.freeze({ min: 1, max: 100 }),
  // One import at a time
  perImport: 500,
});
// What a link may ask to be filled at the click
export const URL_PLACEHOLDERS = Object.freeze(['destination', 'country', 'checkin', 'checkout']);
// A picture in the public bucket: no "..", never SVG
export const OFFER_IMAGE_KEY_PATTERN = /^(?!.*\.\.)[A-Za-z0-9][A-Za-z0-9/_.-]*\.(avif|webp|jpe?g|png)$/;

// Every field an offer has: one left out of an imported offer goes back to its default,
// so the file is the whole truth about each offer it names
export const OFFER_IMPORT_DEFAULTS = Object.freeze({
  blurb: null,
  countryCode: null,
  imageKey: null,
  weight: 1,
  active: true,
  startsAt: null,
  endsAt: null,
});

// As the server's sanitizeText: no tags or control characters (tabs and line breaks
// stay), trimmed, cut to `max`; null when nothing is left
export const cleanOfferText = (value, max) => (value == null ? null : serverText(value).slice(0, max) || null);

/** An https link with only known placeholders in it, or null. */
export function checkOfferUrl(value) {
  if (typeof value !== 'string' || !value || value.length > OFFER_LIMITS.url) return null;
  const placeholders = [...value.matchAll(/\{([^{}]*)\}/g)].map((m) => m[1]);
  if (placeholders.some((name) => !URL_PLACEHOLDERS.includes(name))) return null;
  // Parse with the placeholders filled, so a URL with them in the path or query is valid;
  // filled two ways, the host must come out the same (no placeholder in the host: the
  // server's rule, 19 Nov 2026)
  let parsed;
  let other;
  try {
    parsed = new URL(value.replace(/\{[a-z]+\}/g, 'x'));
    other = new URL(value.replace(/\{[a-z]+\}/g, 'y'));
  } catch {
    return null;
  }
  if (parsed.origin !== other.origin) return null;
  if (parsed.protocol !== 'https:' || parsed.username || parsed.password) return null;
  return value;
}

/** Is an offer showing now? */
export const offerIsLive = (offer, now = new Date()) =>
  offer.active &&
  (!offer.startsAt || new Date(offer.startsAt) <= now) &&
  (!offer.endsAt || new Date(offer.endsAt) > now);

/** The offers in an import (`{ offers: [...] }` or a bare list), or null. */
export const offersIn = (payload) =>
  Array.isArray(payload) ? payload : Array.isArray(payload?.offers) ? payload.offers : null;

/** The partner's link with its placeholders filled (URL-encoded; empty when unknown). */
export const fillOfferUrl = (url, context = {}) =>
  url.replace(/\{(destination|country|checkin|checkout)\}/g, (_, name) => encodeURIComponent(context[name] ?? ''));
