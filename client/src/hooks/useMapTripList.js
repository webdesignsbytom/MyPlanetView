import { useEffect, useState } from 'react';
// Api
import { getMapTrips } from '@/api/travelApi';
// Utils
import { FOR_THE_VISIT, ask, prefetch, recall } from '@/utils/data/panelCache';

// A map's trips, kept for the visit (utils/data/panelCache.js), for the trip page's "All trips":
// fetched as the trip page opens, so the list opens at once, and asked again quietly each time
const keyOf = (mapId) => `mapTrips:${mapId}`;
const fetcher = (mapId) => () => getMapTrips(mapId);
const toTrips = (reply) => reply?.trips || [];

/** Start fetching a map's trips before the list is opened. */
export function preloadMapTripList(mapId) {
  if (mapId) prefetch(keyOf(mapId), fetcher(mapId), toTrips);
}

/**
 * `{ trips, error }` for a map: the kept copy at once (null with none yet), replaced by a fresh
 * one as it arrives. A failure says so only when there's nothing to show.
 */
export default function useMapTripList(mapId, { enabled = true } = {}) {
  const [state, setState] = useState(() => ({ trips: (enabled && mapId && recall(keyOf(mapId), FOR_THE_VISIT)) || null, error: null }));

  useEffect(() => {
    if (!enabled || !mapId) return undefined;
    let cancelled = false;
    ask(keyOf(mapId), fetcher(mapId), toTrips)
      .then((trips) => {
        if (!cancelled) setState({ trips, error: null });
      })
      .catch((err) => {
        if (!cancelled) setState((prev) => (prev.trips ? prev : { trips: null, error: err.friendlyMessage || 'The trips could not be loaded.' }));
      });
    return () => {
      cancelled = true;
    };
  }, [mapId, enabled]);

  return state;
}
