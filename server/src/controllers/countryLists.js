// Every country ticket's first page of photos and of moments, in one reply (docs/API.md
// "Country lists"; 19 Nov 2026, the audit). The map page fetches them all behind its loading
// screen (the user's wish, 17 Nov 2026: no spinner in a ticket), which took a request per
// country with photos and per country with moments: about a hundred on a well-travelled map,
// six at a time, every one counted against the rate limits (a share link's browse limit
// too). Each page is the one its list answers, by the list's rules (photoCountryPages beside
// photoPage, momentCountryPages beside momentPage): hidden photos and moments, videos still
// converting, never GPS or best copies. Since 31 Dec 2026 (the audit's SPD-1) each kind's pages
// come from one numbered query, not a query or two per country (about 250 on a 100-country map,
// holding most of the instance's database connections while they ran).
import { DOMAINS, EVENT_MESSAGES, sendDataResponse } from '../utils/responses/responses.js';
import { canView } from '../utils/access.js';
import { badRequest, handler, loadMap, notFound } from './helpers/travel.js';
import { photoCountryPages } from './photos.js';
import { momentCountryPages } from './moments.js';

const D = DOMAINS.maps;
// More than every place on a map (countries, special places, the UK's nations, regions)
const CODES_MAX = 300;

// 'FR,IT' -> ['FR', 'IT'] (each once); [] for none; null when it isn't a list of codes
function codeList(value) {
  if (value === undefined || value === '') return [];
  if (typeof value !== 'string') return null;
  const codes = [...new Set(value.split(','))];
  if (codes.length > CODES_MAX || codes.some((code) => !/^[A-Z]{2}$/.test(code))) return null;
  return codes;
}

/**
 * `query`: `photos` and `moments` (comma-separated country codes), `limit` and `display` (as
 * the photo list's), `momentLimit` (as the moment list's `limit`).
 * -> `{ photos: { [code]: { photos, nextCursor, total } }, moments: { [code]: { moments, nextCursor } } }`,
 * or `{ error }`
 */
export async function countryListPages({ query, mapId, role, photoAccess }) {
  const photoCodes = codeList(query.photos);
  const momentCodes = codeList(query.moments);
  if (!photoCodes || !momentCodes) return { error: EVENT_MESSAGES.malformedData };
  const [photos, moments] = await Promise.all([
    photoCountryPages({ query: { limit: query.limit, display: query.display }, codes: photoCodes, mapId, role }),
    momentCountryPages({ query: { limit: query.momentLimit }, codes: momentCodes, mapId, role, photoAccess }),
  ]);
  const failed = [photos, moments].find((result) => result.error);
  if (failed) return { error: failed.error };
  return { photos: photos.pages, moments: moments.pages };
}

export const getCountryListsHandler = handler(D, 'Get country lists', async (req, res) => {
  const { map, role } = await loadMap(req, req.params.mapId);
  if (!canView(role)) return notFound(req, res, D, EVENT_MESSAGES.mapNotFound);
  const result = await countryListPages({ query: req.query || {}, mapId: map.id, role, photoAccess: { mapRole: role, trip: null } });
  if (result.error) return badRequest(req, res, D, result.error);
  return sendDataResponse(res, 200, result);
});
