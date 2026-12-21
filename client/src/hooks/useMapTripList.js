import { useEffect, useState } from 'react';
// Api
import { getMapTrips } from '@/api/travelApi';
// Utils
import { FOR_THE_VISIT, ask, prefetch, recall } from '@/utils/data/panelCache';

// A map's trips and its name, kept for the visit (utils/data/panelCache.js), for the map's trips
// page (pages/trips/MapTripsPage.jsx; 21 Dec 2026): fetched as a trip's page opens, so its "All
// trips" opens the page whole, and asked again quietly each time
const keyOf = (mapId) => `mapTrips:${mapId}`;
const fetcher = (mapId) => () => getMapTrips(mapId);
const toList = (reply) => ({ trips: reply?.trips || [], map: reply?.map || null });

/** Start fetching a map's trips before its page is opened. */
export function preloadMapTripList(mapId) {
  if (mapId) prefetch(keyOf(mapId), fetcher(mapId), toList);
}

const fromKept = (kept) => ({ trips: kept?.trips || null, map: kept?.map || null, error: null });

/**
 * `{ trips, map, error }` for a map (`map` its id and name): the kept copy at once (trips null with
 * none yet), replaced by a fresh one as it arrives. A failure says so only when there's nothing to
 * show.
 */
export default function useMapTripList(mapId, { enabled = true } = {}) {
  const [state, setState] = useState(() => fromKept(enabled && mapId ? recall(keyOf(mapId), FOR_THE_VISIT) : null));

  useEffect(() => {
    if (!enabled || !mapId) return undefined;
    let cancelled = false;
    ask(keyOf(mapId), fetcher(mapId), toList)
      .then((list) => {
        if (!cancelled) setState(fromKept(list));
      })
      .catch((err) => {
        if (!cancelled) setState((prev) => (prev.trips ? prev : { trips: null, map: null, error: err.friendlyMessage || 'The trips could not be loaded.' }));
      });
    return () => {
      cancelled = true;
    };
  }, [mapId, enabled]);

  return state;
}
