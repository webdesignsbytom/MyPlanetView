import { useCallback, useEffect, useRef, useState } from 'react';
// Api
import { continueTravelCopy } from '@/api/travelCopiesApi';
// Utils
import { fetchTravelCopies, forgetCopiedOnto, keptTravelCopies, rememberTravelCopy } from '@/utils/travelCopies/travelCopyCache';

// A wait between runs when one made no progress (another run is copying it)
const IDLE_WAIT_MS = 2000;
const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

/**
 * A map's requests to copy travels (docs/API.md, "Travel copies"), for its owner or a
 * co-owner: `incoming` (from this map, to decide) and `outgoing` (onto it, asked by them).
 * An approved copy is carried on here, a run after another, until it's done (the daily cron
 * finishes any left). `put(request)` puts a changed request in its list.
 * Kept for the visit (utils/travelCopies/travelCopyCache.js, loaded behind the map's loading
 * screen; 8 Dec 2026): shown at once, and asked for again quietly.
 */
export default function useMapTravelCopies(mapId, { enabled = true } = {}) {
  const [state, setState] = useState(() => {
    const kept = enabled && mapId ? keptTravelCopies(mapId) : null;
    return kept ? { ...kept, loading: false, error: null } : { incoming: [], outgoing: [], loading: enabled, error: null };
  });
  const alive = useRef(true);
  const running = useRef(new Set());

  // `quiet`: the kept lists are showing, so a failure isn't worth saying
  const load = useCallback(
    async ({ quiet = false } = {}) => {
      if (!enabled || !mapId) return;
      try {
        const { incoming, outgoing } = await fetchTravelCopies(mapId);
        if (alive.current) setState({ incoming, outgoing, loading: false, error: null });
      } catch (err) {
        if (alive.current && !quiet) setState((s) => ({ ...s, loading: false, error: err.friendlyMessage || 'The requests couldn’t be loaded.' }));
      }
    },
    [mapId, enabled],
  );
  const reload = useCallback(() => load(), [load]);

  useEffect(() => {
    alive.current = true;
    load({ quiet: Boolean(mapId && keptTravelCopies(mapId)) });
    return () => {
      alive.current = false;
    };
  }, [load, mapId]);

  const put = useCallback((request) => {
    rememberTravelCopy(request);
    setState((s) => {
      const swap = (list) => list.map((r) => (r.id === request.id ? { ...r, ...request } : r));
      return { ...s, incoming: swap(s.incoming), outgoing: swap(s.outgoing) };
    });
  }, []);

  // Carry each approved copy on to the end, one run at a time
  useEffect(() => {
    for (const request of [...state.incoming, ...state.outgoing]) {
      if (request.status !== 'APPROVED' || running.current.has(request.id)) continue;
      running.current.add(request.id);
      (async () => {
        let current = request;
        try {
          while (alive.current && current.status === 'APPROVED') {
            const before = current.progress.done;
            current = (await continueTravelCopy(current.id)).request;
            if (!current) break;
            // What it copied shows on the map it copies onto (finding 31), even after this page has gone
            forgetCopiedOnto(current);
            if (alive.current) put(current);
            if (current.status === 'APPROVED' && current.progress.done === before) await wait(IDLE_WAIT_MS);
          }
        } catch {
          // Left for the next visit, or the daily cron
        } finally {
          running.current.delete(request.id);
        }
      })();
    }
  }, [state.incoming, state.outgoing, put]);

  return { ...state, reload, put };
}
