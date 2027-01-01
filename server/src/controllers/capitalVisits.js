// The capital cities checklist (docs/API.md "Capital cities"; 10 Dec 2026, the user's idea,
// docs/history/HISTORY.md job 19): an editor ticks a capital "been here", which marks its place visited,
// as a landmark's tick does. Everyone who can see the map sees the ticks (its reply's
// `tickedCapitalKeys`); only editors get the photos' suggestions.
import { DOMAINS, EVENT_MESSAGES, sendDataResponse } from '../utils/responses/responses.js';
import { logEvent } from '../utils/events/logEvent.js';
import { createMapEvent } from '../event/travelUtils.js';
import { canEdit } from '../utils/access.js';
import { capitalByKey, capitalPlace, capitalSuggestions, parseCapitalKey } from '../utils/capitals.js';
import { findPhotoSquares, findTickedCapitalKeys, tickCapitalInDB, untickCapitalInDB } from '../domain/capitalVisits.js';
import { denyUnless, handler, loadMap, notFound } from './helpers/travel.js';

const D = DOMAINS.maps;

async function load(req, res) {
  const { map, role } = await loadMap(req, req.params.mapId);
  if (denyUnless(req, res, D, role, canEdit, EVENT_MESSAGES.mapNotFound)) return null;
  const key = parseCapitalKey(req.params.capitalKey);
  if (!key) {
    notFound(req, res, D, EVENT_MESSAGES.capitalNotFound);
    return null;
  }
  return { map, capital: capitalByKey(key) };
}

// PUT /maps/:mapId/capitals/:capitalKey/been -> { capitalKey, been: true, countryCode }
export const tickCapitalHandler = handler(D, 'Tick capital', async (req, res) => {
  const found = await load(req, res);
  if (!found) return undefined;
  const { map, capital } = found;
  const place = capitalPlace(capital, Boolean(map.splitUk));
  await tickCapitalInDB({ mapId: map.id, capitalKey: capital.key, userId: req.user.id, place });
  logEvent(createMapEvent({ user: req.user, action: 'Capital Ticked', id: map.id, detail: `capital=${capital.key}`, statusCode: 200 }));
  return sendDataResponse(res, 200, { capitalKey: capital.key, been: true, countryCode: place });
});

// DELETE /maps/:mapId/capitals/:capitalKey/been -> { capitalKey, been: false }
export const untickCapitalHandler = handler(D, 'Untick capital', async (req, res) => {
  const found = await load(req, res);
  if (!found) return undefined;
  await untickCapitalInDB(found.map.id, found.capital.key);
  return sendDataResponse(res, 200, { capitalKey: found.capital.key, been: false });
});

// GET /maps/:mapId/capitals/suggestions -> { suggestions: [{ key, photos }] }: editors only,
// as the photos' positions are theirs alone
export const capitalSuggestionsHandler = handler(D, 'Capital suggestions', async (req, res) => {
  const { map, role } = await loadMap(req, req.params.mapId);
  if (denyUnless(req, res, D, role, canEdit, EVENT_MESSAGES.mapNotFound)) return undefined;
  const [squares, ticked] = await Promise.all([findPhotoSquares(map.id), findTickedCapitalKeys(map.id)]);
  return sendDataResponse(res, 200, { suggestions: capitalSuggestions(squares, ticked) });
});
