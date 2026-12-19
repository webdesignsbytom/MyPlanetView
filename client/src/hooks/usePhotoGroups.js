import { useEffect, useRef, useState } from 'react';
// Api
import { getPhotoGroups } from '@/api/travelApi';
// Utils
import { ask, prefetch, recall, refetch } from '@/utils/data/panelCache';

// Kept in the panel cache for the visit (as the other panels' lists): the album and every country
// ticket read the one copy
const groupsKey = ({ mapId = null, shareCode = null }) => `photo-groups:${shareCode ? `share:${shareCode}` : `map:${mapId}`}`;

/** A map's photo folders fetched and kept (the map page, behind its loading screen). Settles, never rejects. */
export const preloadPhotoGroups = (where) => prefetch(groupsKey(where), () => getPhotoGroups(where));

/**
 * A map's photo folders (docs/API.md "Photo folders"): `{ total, countries, unplaced, trips,
 * noTrip, groups }`, on a map or through its link. A kept copy shows at once and is asked for
 * again quietly; `version` going up (photos changed: an upload, an edit, a delete) asks again
 * whatever is kept. `showFor`: how long a kept copy shows (panelCache `recall`: 20 minutes, or
 * FOR_THE_VISIT, as a country's ticket asks; 19 Dec 2026). -> `{ groups, loading, error }`
 */
export default function usePhotoGroups({ mapId = null, shareCode = null, version = 0, enabled = true, showFor = undefined }) {
  const where = mapId || shareCode ? { mapId, shareCode } : null;
  const key = where ? groupsKey(where) : null;
  const [state, setState] = useState(() => {
    const kept = enabled && key ? recall(key, showFor) : null;
    return { key, groups: kept, loading: Boolean(enabled && key && !kept), error: null };
  });
  const runRef = useRef(0);
  const seenVersion = useRef(version);

  useEffect(() => {
    if (!enabled || !key) return undefined;
    const run = ++runRef.current;
    const kept = recall(key, showFor);
    const changed = seenVersion.current !== version;
    seenVersion.current = version;
    setState((prev) => ({ key, groups: kept ?? (prev.key === key ? prev.groups : null), loading: !kept, error: null }));
    const target = { mapId, shareCode };
    const asking = changed
      ? refetch(key, () => getPhotoGroups(target)).then(() => recall(key))
      : ask(key, () => getPhotoGroups(target));
    asking.then(
      (groups) => {
        if (run === runRef.current && groups) setState({ key, groups, loading: false, error: null });
      },
      (err) => {
        if (run === runRef.current) setState((prev) => ({ ...prev, loading: false, error: err.friendlyMessage || 'The folders could not be loaded.' }));
      },
    );
    return () => {
      runRef.current += 1;
    };
  }, [enabled, key, mapId, shareCode, version, showFor]);

  const current = state.key === key ? state : { groups: null, loading: Boolean(enabled && key), error: null };
  return { groups: current.groups, loading: current.loading, error: current.error };
}
