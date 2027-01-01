// Collecting landmarks (docs/API.md "Collecting"; 21 Nov 2026, the user's wish): an editor
// ticks a landmark "been here" when there's no photo to stamp the passport with. The checklist
// (and "23 of 1,273 World Heritage Sites") counts a tick or a stamp; ticking marks the
// landmark's place visited. Everyone who can see the map sees the ticks (its reply's
// `tickedLandmarkIds`). Each tick has the day they were there, `beenOn` (2 Jan 2027, the user:
// "start adding dates to these landmarks ... so it can count them", the year in travel), filled
// as it's ticked from what the map knows (utils/landmarkVisitDay.js), and set or cleared by hand.
import { DOMAINS, EVENT_MESSAGES, sendDataResponse } from '../utils/responses/responses.js';
import { logEvent } from '../utils/events/logEvent.js';
import { createMapEvent } from '../event/travelUtils.js';
import { canEdit } from '../utils/access.js';
import { isUuid, parseDateOnly, toDateOnly } from '../utils/travelValidation.js';
import { landmarkPlace } from '../utils/ukNations.js';
import { landmarkVisitDay } from '../utils/landmarkVisitDay.js';
import { visitDay } from '../utils/firstVisits.js';
import { findLandmarkById } from '../domain/places.js';
import { findLandmarkDayFacts, findLandmarkTick, setLandmarkTickDayInDB, tickLandmarkInDB, untickLandmarkInDB } from '../domain/landmarkVisits.js';
import { badRequest, denyUnless, handler, loadMap, notFound } from './helpers/travel.js';

const D = DOMAINS.maps;

async function load(req, res) {
  const { map, role } = await loadMap(req, req.params.mapId);
  if (denyUnless(req, res, D, role, canEdit, EVENT_MESSAGES.mapNotFound)) return null;
  const landmark = isUuid(req.params.landmarkId) ? await findLandmarkById(req.params.landmarkId) : null;
  if (!landmark) {
    notFound(req, res, D, EVENT_MESSAGES.landmarkNotFound);
    return null;
  }
  return { map, landmark };
}

// PUT /maps/:mapId/landmarks/:landmarkId/been -> { landmarkId, been: true, countryCode, beenOn }
// A new tick is dated from what the map knows (its photos there, its completed trips' stops there,
// its place's "First went"), else left empty; ticked again, it keeps its day
export const tickLandmarkHandler = handler(D, 'Tick landmark', async (req, res) => {
  const found = await load(req, res);
  if (!found) return undefined;
  const { map, landmark } = found;
  const place = landmarkPlace(landmark, Boolean(map.splitUk));
  const existing = await findLandmarkTick(map.id, landmark.id);
  const day = existing ? null : landmarkVisitDay({ landmark, ...(await findLandmarkDayFacts(map.id, landmark, place)) });
  const tick = await tickLandmarkInDB({ mapId: map.id, landmarkId: landmark.id, userId: req.user.id, place, beenOn: parseDateOnly(day).value ?? null });
  logEvent(createMapEvent({ user: req.user, action: 'Landmark Ticked', id: map.id, detail: `landmark=${landmark.id}`, statusCode: 200 }));
  return sendDataResponse(res, 200, { landmarkId: landmark.id, been: true, countryCode: place, beenOn: toDateOnly(tick?.beenOn ?? null) });
});

// PATCH /maps/:mapId/landmarks/:landmarkId/been { beenOn: 'YYYY-MM-DD' | null } -> { landmarkId, beenOn }
// The day they were there set by hand, or cleared (a day from 1900 to today, as "First went")
export const setLandmarkDayHandler = handler(D, 'Date landmark', async (req, res) => {
  const found = await load(req, res);
  if (!found) return undefined;
  const { map, landmark } = found;
  const body = req.body || {};
  const parsed = parseDateOnly(body.beenOn);
  if (!parsed.ok || parsed.value === undefined || (parsed.value && !visitDay(parsed.value))) return badRequest(req, res, D, EVENT_MESSAGES.invalidLandmarkDay);
  const { count } = await setLandmarkTickDayInDB(map.id, landmark.id, parsed.value);
  if (!count) return notFound(req, res, D, EVENT_MESSAGES.landmarkNotTicked);
  logEvent(createMapEvent({ user: req.user, action: 'Landmark Dated', id: map.id, detail: `landmark=${landmark.id}`, statusCode: 200 }));
  return sendDataResponse(res, 200, { landmarkId: landmark.id, beenOn: toDateOnly(parsed.value) });
});

// DELETE /maps/:mapId/landmarks/:landmarkId/been -> { landmarkId, been: false }
export const untickLandmarkHandler = handler(D, 'Untick landmark', async (req, res) => {
  const found = await load(req, res);
  if (!found) return undefined;
  await untickLandmarkInDB(found.map.id, found.landmark.id);
  return sendDataResponse(res, 200, { landmarkId: found.landmark.id, been: false });
});
