// The picture across the top of the trip planner (19 Dec 2026, the user's design: Machu Picchu
// over "Plan a trip" for a trip to Peru). The planned place's best-known landmark with a photo:
// a postcard's 1200 × 800 copy first (the public bucket's postcardPhotos/), else a landmark
// list's 480 px one; among them, the country's guide's order of its landmarks first, then
// landmarks before cities before the wilderness, then A to Z. A Commons photo carries the credit
// its licence asks for (landmarkPhotos.js). A trip planned to nowhere yet, or to a place with no
// photo, gets the world map in its countries' colours (planTripWorld.js; the user's wish: "a
// picture of the world or something. no the globe. but lots of countries"), drawn, so no credit.
// Utils
import { mediaUrlFrom } from '@/utils/media/mediaUrl';
import { landmarkPhotoInfo } from '@/utils/map/landmarkPhotoInfo';

// What a postcard photo is of (postcardPhotos.js): a landmark, a city, the wilderness
const GROUP_ORDER = 'lcw';

/** The picture with no place, or none to show: the world map, drawn (`world`), with no credit */
export const PLAN_TRIP_WORLD = Object.freeze({ key: 'world', world: true, credit: null });

/**
 * The landmark whose photo tops the planner, or null. `landmarks` are the place's (useLandmarks's
 * list for it, a UK nation's or a region's own); `famous` its country's guide's list
 * (COUNTRY_LANDMARKS), best-known first; `postcardPhotos` POSTCARD_PHOTOS; `photos` the landmark
 * photos' credits (landmarkPhotos.js), or null.
 */
export function planTripLandmark(landmarks, { famous = [], postcardPhotos = {}, photos = null } = {}) {
  const fame = new Map(famous.map((landmark, i) => [landmark.wikidataId, i]));
  const rank = (landmark) => fame.get(landmark.wikidataId) ?? Infinity;
  const group = (landmark) => GROUP_ORDER.indexOf(postcardPhotos[landmark.slug]);
  const byFame = (a, b) => (rank(a) === rank(b) ? 0 : rank(a) - rank(b)) || group(a) - group(b) || a.name.localeCompare(b.name);
  const big = landmarks.filter((landmark) => postcardPhotos[landmark.slug]).sort(byFame);
  if (big.length) return big[0];
  return landmarks.filter((landmark) => landmarkPhotoInfo(photos, landmark.slug)).sort(byFame)[0] || null;
}

/**
 * The planner's picture for a place: its landmark's photo, the biggest copy there is, named for
 * the landmark and with its credit, else PLAN_TRIP_WORLD. -> `{ key, src, webp, avif, alt,
 * credit: { author, licence, licenceUrl, source } }`
 */
export function planTripPicture(landmarks, data = {}) {
  const landmark = planTripLandmark(landmarks, data);
  if (!landmark) return PLAN_TRIP_WORLD;
  const info = landmarkPhotoInfo(data.photos, landmark.slug);
  const credit = info ? { author: info.author, licence: info.licence, licenceUrl: info.licenceUrl, source: info.source } : null;
  if (data.postcardPhotos?.[landmark.slug]) {
    // Its postcard copy is the same Commons photo, cropped: never shown without its credit
    if (!credit) return PLAN_TRIP_WORLD;
    const src = mediaUrlFrom({ objectKey: `postcardPhotos/${landmark.slug}-1200.webp` });
    return { key: landmark.slug, src, webp: null, avif: null, alt: landmark.name, credit };
  }
  return { key: landmark.slug, src: info.webp, webp: null, avif: info.avif, alt: landmark.name, credit };
}
