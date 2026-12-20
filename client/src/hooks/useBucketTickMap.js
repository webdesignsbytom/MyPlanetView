import { useCallback, useEffect, useState } from 'react';
// Api
import { getMap, getMapTrips } from '@/api/travelApi';

/**
 * What ticking a thing off needs to know about its map, on the bucket list's own page (20 Dec
 * 2026, the user's wish: tick it off there as on the map): the map's details (its travellers, its
 * visits, its upload rules and photo counts, its role) and its trips, both read as the page opens
 * (`enabled`: the map's editors, with something still to do), so the tick's dialog opens at once.
 * `{ map, trips, error, reload }`; `reload()` reads them again (after a tick: its country may be
 * marked, its photos counted). A failure says so only while there's nothing to show.
 */
export default function useBucketTickMap(mapId, { enabled = true } = {}) {
  const [state, setState] = useState({ mapId: null, map: null, trips: null, error: null });
  const [round, setRound] = useState(0);

  useEffect(() => {
    if (!enabled || !mapId) return undefined;
    let cancelled = false;
    Promise.all([getMap(mapId), getMapTrips(mapId)])
      .then(([{ map }, { trips }]) => {
        if (!cancelled) setState({ mapId, map, trips: trips || [], error: null });
      })
      .catch((err) => {
        if (cancelled) return;
        const error = err?.friendlyMessage || 'The map could not be loaded just now.';
        setState((prev) => (prev.mapId === mapId && prev.map ? prev : { mapId, map: null, trips: null, error }));
      });
    return () => {
      cancelled = true;
    };
  }, [mapId, enabled, round]);

  const reload = useCallback(() => setRound((n) => n + 1), []);
  // Another map's, from before the page moved on, is never shown
  const own = state.mapId === mapId;
  return { map: own ? state.map : null, trips: own ? state.trips : null, error: own ? state.error : null, reload };
}
