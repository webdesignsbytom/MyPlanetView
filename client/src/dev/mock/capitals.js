// Mock mode only: the capitals the map's photos suggest (docs/API.md "Capital cities"), a copy of
// the server's utils/capitals.js capitalSuggestions (compared by a test), over the store's photos.
import { CAPITALS } from '@/utils/map/capitalRules';
import { placeOnMap } from '@/utils/map/ukNations';
import { getDb } from './store';

export const CAPITAL_SUGGESTION_KM = 20;

// The great-circle distance in metres (the server's landmarkMatch.js haversineMeters)
function haversineMeters(lat1, lng1, lat2, lng2) {
  const toRad = (deg) => (deg * Math.PI) / 180;
  const dLat = toRad(lat2 - lat1);
  const dLng = toRad(lng2 - lng1);
  const a = Math.sin(dLat / 2) ** 2 + Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLng / 2) ** 2;
  return 2 * 6371000 * Math.asin(Math.sqrt(a));
}

/** The server's capitalSuggestions: `squares` `[{ countryCode, lat, lng, photos }]` -> `[{ key, photos }]`. */
export function capitalSuggestions(squares = [], tickedKeys = []) {
  const ticked = new Set(tickedKeys);
  const found = new Map();
  for (const square of squares) {
    const lat = Number(square.lat);
    const lng = Number(square.lng);
    if (!Number.isFinite(lat) || !Number.isFinite(lng)) continue;
    const place = square.countryCode ? placeOnMap(square.countryCode, false) : null;
    for (const capital of CAPITALS) {
      if (ticked.has(capital.key) || (place && capital.countryCode !== place)) continue;
      const km = haversineMeters(lat, lng, capital.lat, capital.lng) / 1000;
      if (km > CAPITAL_SUGGESTION_KM) continue;
      const kept = found.get(capital.key) ?? { key: capital.key, photos: 0, km };
      kept.photos += Number(square.photos) || 0;
      kept.km = Math.min(kept.km, km);
      found.set(capital.key, kept);
    }
  }
  return [...found.values()].sort((a, b) => a.km - b.km || b.photos - a.photos).map(({ key, photos }) => ({ key, photos }));
}

/** The map's photos with a position in tenth-of-a-degree squares, as the server's query groups them. */
export function photoSquares(mapId) {
  const squares = new Map();
  for (const photo of getDb().photos) {
    if (photo.mapId !== mapId || !Number.isFinite(photo.latitude) || !Number.isFinite(photo.longitude)) continue;
    const lat = Math.round(photo.latitude * 10) / 10;
    const lng = Math.round(photo.longitude * 10) / 10;
    const key = `${photo.countryCode ?? ''}|${lat}|${lng}`;
    const square = squares.get(key) ?? { countryCode: photo.countryCode ?? null, lat, lng, photos: 0 };
    square.photos += 1;
    squares.set(key, square);
  }
  return [...squares.values()];
}

/** The keys a map has ticked, in the order ticked. */
export const tickedCapitalKeys = (mapId) =>
  (getDb().capitalVisits || [])
    .filter((v) => v.mapId === mapId)
    .sort((a, b) => String(a.createdAt).localeCompare(String(b.createdAt)) || a.capitalKey.localeCompare(b.capitalKey))
    .map((v) => v.capitalKey);
