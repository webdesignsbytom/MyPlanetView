// A map's requests to copy travels, kept for the visit (8 Dec 2026, the user's wish: the map page
// loads the person's travels behind its loading screen, so the rest of the map rarely has
// anything to load). For its owner or a co-owner: the requests to and from the map (GET
// …/travel-copies, docs/API.md "Travel copies"), and each one waiting on their answer with its
// trips, moments and photos (GET /travel-copies/:id), so the luggage tag, Settings and "Review it"
// show them at once. In the panel cache (utils/data/panelCache.js: in memory, shown for 20
// minutes, cleared on signing in or out).
import { getMapTravelCopies, getTravelCopy } from '@/api/travelCopiesApi';
import { forget, forgetMap, inFlight, prefetch, recall, remember } from '@/utils/data/panelCache';

const listsKey = (mapId) => `travel-copies:${mapId}`;
const requestKey = (id) => `travel-copy:${id}`;

/** The map's requests kept for this visit (`{ incoming, outgoing }`), or null. */
export const keptTravelCopies = (mapId) => recall(listsKey(mapId));

/** One request kept with its trips, moments and photos, or null. */
export const keptTravelCopy = (id) => recall(requestKey(id));

/** The requests waiting on this map's answer: what "Review it" opens. */
export const waitingForAnswer = (lists) => (lists?.incoming ?? []).filter((r) => r.status === 'PENDING' && r.canDecide);

/**
 * The map's requests fetched and kept (unless they were in the last 20 minutes, or are on their
 * way), then each one waiting on an answer. Settles, never rejects.
 */
export async function preloadTravelCopies(mapId) {
  try {
    await prefetch(listsKey(mapId), () => getMapTravelCopies(mapId));
    const waiting = waitingForAnswer(keptTravelCopies(mapId));
    await Promise.all(waiting.map((r) => prefetch(requestKey(r.id), () => getTravelCopy(r.id), (reply) => reply.request)));
  } catch {
    // Each is asked for again where it shows
  }
}

// Kept afresh: a fetch on its way from before is dropped, so its older answer never lands
const keep = (key, value) => {
  forget(key);
  remember(key, value);
};

/** The map's requests as they are now, asked for and kept. Rejects as getMapTravelCopies does. */
export async function fetchTravelCopies(mapId) {
  const { incoming = [], outgoing = [] } = await getMapTravelCopies(mapId);
  const lists = { incoming, outgoing };
  keep(listsKey(mapId), lists);
  return lists;
}

// Each request's last change here, by a counter: a fetch asked for before it never replaces it
let clock = 0;
const changedAt = new Map();

/**
 * One request as it is now, asked for and kept; if it was changed here while on its way (approved,
 * declined), the change is newer and is what's given. Rejects as getTravelCopy does.
 */
export async function fetchTravelCopy(id) {
  const asked = clock;
  const { request } = await getTravelCopy(id);
  if ((changedAt.get(id) ?? 0) > asked) return keptTravelCopy(id) ?? request;
  keep(requestKey(id), request);
  return request;
}

/** One request: the one on its way behind the loading screen, else asked for (fetchTravelCopy). */
export async function loadTravelCopy(id) {
  const coming = inFlight(requestKey(id));
  if (coming) {
    try {
      return (await coming).request;
    } catch {
      // Asked for again below, so a failure is said by the dialog
    }
  }
  return fetchTravelCopy(id);
}

/**
 * A run of a copy answered (carried on, or done): it puts trips, moments and photos on the map
 * it copies onto, so what the map page kept of that map goes, and it's fetched afresh when it
 * opens (1 Jan 2027, the browser test run's finding 31: photos added away from the map page didn't
 * show on it). Before rememberTravelCopy, which then keeps the request in the other map's list.
 */
export function forgetCopiedOnto(request) {
  if (request?.toMap?.id) forgetMap(request.toMap.id);
}

/**
 * A request changed here (approved, declined, carried on): kept as it now is, in its own place
 * and in both its maps' lists, each field it doesn't carry (its trips and photos) kept as it was.
 */
export function rememberTravelCopy(request) {
  if (!request?.id) return;
  changedAt.set(request.id, ++clock);
  const kept = keptTravelCopy(request.id);
  if (kept) keep(requestKey(request.id), { ...kept, ...request });
  for (const mapId of new Set([request.fromMap?.id, request.toMap?.id].filter(Boolean))) {
    const lists = keptTravelCopies(mapId);
    if (!lists) continue;
    const swap = (list) => list.map((r) => (r.id === request.id ? { ...r, ...request } : r));
    keep(listsKey(mapId), { incoming: swap(lists.incoming), outgoing: swap(lists.outgoing) });
  }
}
