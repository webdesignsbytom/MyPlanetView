// A map's flight log, kept for the visit (8 Dec 2026, the user's wish: the map page loads the
// person's travels behind its loading screen, so the rest of the map rarely has anything to
// load): the log (GET /maps/:mapId/flights, docs/API.md "Flights") in the panel cache
// (utils/data/panelCache.js: in memory, shown for 20 minutes, cleared on signing in or out), and
// the airports' data once the log has flights, so FlightLogDialog opens with its stamps at once.
import { getMapFlights } from '@/api/flightsApi';
import { forget, inFlight, prefetch, recall, remember } from '@/utils/data/panelCache';
import { loadAirports } from './airports';

const logKey = (mapId) => `flight-log:${mapId}`;

/** The map's flight log kept for this visit (`{ flights, totals }`), or null. */
export const keptFlightLog = (mapId) => recall(logKey(mapId));

/**
 * The log fetched and kept (unless it was in the last 20 minutes, or is on its way), then the
 * airports' data when it has flights: a map with none never downloads them. Settles, never rejects.
 */
export async function preloadFlightLog(mapId) {
  await prefetch(logKey(mapId), () => getMapFlights(mapId));
  if (keptFlightLog(mapId)?.flights?.length) await loadAirports().catch(() => {});
}

/**
 * The log as it is now, asked for and kept. A fetch still on its way from before is dropped, so
 * its older answer never replaces this one. Rejects as getMapFlights does.
 */
export async function fetchFlightLog(mapId) {
  const log = await getMapFlights(mapId);
  forget(logKey(mapId));
  remember(logKey(mapId), log);
  return log;
}

/** The log: the one on its way behind the loading screen, else asked for (fetchFlightLog). */
export async function loadFlightLog(mapId) {
  const coming = inFlight(logKey(mapId));
  if (coming) {
    try {
      return await coming;
    } catch {
      // Asked for again below, so a failure is said by the log
    }
  }
  return fetchFlightLog(mapId);
}
