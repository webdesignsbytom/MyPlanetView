// How far apart two places are on the globe: the great circle, by the haversine formula, on the
// Earth's mean radius (6,371.0088 km). One copy for every distance the site works out (26 Dec
// 2026: the copies used two radii, 6,371 and 6,371.0088 km). The server's copy is
// server/src/utils/distance.js, compared by a test.
const EARTH_RADIUS_M = 6371008.8;
const rad = (degrees) => (degrees * Math.PI) / 180;

/** Metres between two latitude/longitude pairs */
export function distanceMeters(lat1, lng1, lat2, lng2) {
  const dLat = rad(lat2 - lat1);
  const dLng = rad(lng2 - lng1);
  const h = Math.sin(dLat / 2) ** 2 + Math.cos(rad(lat1)) * Math.cos(rad(lat2)) * Math.sin(dLng / 2) ** 2;
  return 2 * EARTH_RADIUS_M * Math.asin(Math.min(1, Math.sqrt(h)));
}

/** Km between two `{ latitude, longitude }` */
export const distanceKm = (a, b) => distanceMeters(a.latitude, a.longitude, b.latitude, b.longitude) / 1000;
