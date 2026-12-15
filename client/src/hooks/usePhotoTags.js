import { useCallback, useEffect, useRef, useState } from 'react';
// Api
import { getPhotoTags } from '@/api/travelApi';
// Utils
import { ask, prefetch, recall, refetch, remember } from '@/utils/data/panelCache';

// Kept in the panel cache for the visit (as the album's folders): the album's search and the
// photo pickers read the one copy
const tagsKey = ({ mapId = null, shareCode = null }) => `photo-tags:${shareCode ? `share:${shareCode}` : `map:${mapId}`}`;

/** A map's photo tags fetched and kept (the map page, behind its loading screen). Settles, never rejects. */
export const preloadPhotoTags = (where) => prefetch(tagsKey(where), () => getPhotoTags(where), (reply) => reply.tags || []);

/**
 * A map's photo tags with how many photos have each (docs/API.md "Photo tags and search"):
 * `[{ tag, count }]`, most photos first, on a map or through its link. A kept copy shows at once
 * and is asked for again quietly; `version` going up (photos changed) asks again whatever is
 * kept. `setTags` puts in the list a change answered with (tagging, renaming, deleting).
 * -> `{ tags, loading, error, setTags }`
 */
export default function usePhotoTags({ mapId = null, shareCode = null, version = 0, enabled = true }) {
  const where = mapId || shareCode ? { mapId, shareCode } : null;
  const key = where ? tagsKey(where) : null;
  const [state, setState] = useState(() => {
    const kept = enabled && key ? recall(key) : null;
    return { key, tags: kept, loading: Boolean(enabled && key && !kept), error: null };
  });
  const runRef = useRef(0);
  const seenVersion = useRef(version);

  useEffect(() => {
    if (!enabled || !key) return undefined;
    const run = ++runRef.current;
    const kept = recall(key);
    const changed = seenVersion.current !== version;
    seenVersion.current = version;
    setState((prev) => ({ key, tags: kept ?? (prev.key === key ? prev.tags : null), loading: !kept, error: null }));
    const target = { mapId, shareCode };
    const toTags = (reply) => reply.tags || [];
    // Asked again after a change: refetch settles either way, so a failure with nothing kept is one here
    const asking = changed
      ? refetch(key, () => getPhotoTags(target), toTags).then(() => recall(key) ?? Promise.reject(new Error('No tags')))
      : ask(key, () => getPhotoTags(target), toTags);
    asking.then(
      (tags) => {
        if (run === runRef.current && tags) setState({ key, tags, loading: false, error: null });
      },
      (err) => {
        if (run === runRef.current) setState((prev) => ({ ...prev, loading: false, error: err.friendlyMessage || 'The tags could not be loaded.' }));
      },
    );
    return () => {
      runRef.current += 1;
    };
  }, [enabled, key, mapId, shareCode, version]);

  const setTags = useCallback(
    (tags) => {
      if (!key) return;
      remember(key, tags);
      runRef.current += 1;
      setState({ key, tags, loading: false, error: null });
    },
    [key],
  );

  const current = state.key === key ? state : { tags: null, loading: Boolean(enabled && key), error: null };
  return { tags: current.tags, loading: current.loading, error: current.error, setTags };
}
