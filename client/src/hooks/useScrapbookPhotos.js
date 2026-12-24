import { useCallback, useEffect, useRef, useState } from 'react';
// Api
import { getPhotoPage } from '@/api/travelApi';
// Utils
import { ask, recall, remember } from '@/utils/data/panelCache';

// Enough for a page's prints and the first stretch of its viewer; the viewer asks for more
const PAGE = 30;

const cacheKey = (mapId, subject) => `scrapbookPhotos:${mapId}:${subject}`;
const asList = (page) => ({ photos: page.photos || [], nextCursor: page.nextCursor || null });
// `loaded`: the list has come (so none means it has none)
const empty = { photos: [], nextCursor: null, loading: false, error: null, loaded: false };

/**
 * A sight's photos on its map (the photos confirmed as that landmark, oldest first, with
 * their screen-sized copies for the full-screen viewer; docs/API.md "Photos", `landmark`), for
 * its page on the scrapbook page. Nothing is fetched while `enabled` is false (the page isn't
 * near the screen yet); once fetched it's kept for the visit's panel cache, so sorting again
 * or coming back shows it at once. `loadMore()` adds the next page (the viewer, near the end).
 * With no `landmarkId` and a `country` (24 Dec 2026, a country's own page), the map's photos of
 * that country instead (docs/API.md "Photos", `country`).
 */
export default function useScrapbookPhotos(mapId, landmarkId, { enabled = true, country = null } = {}) {
  const subject = landmarkId || (country ? `country:${country}` : null);
  const key = mapId && subject ? cacheKey(mapId, subject) : null;
  const [state, setState] = useState(() => {
    const kept = key ? recall(key) : null;
    return kept ? { ...kept, loading: false, error: null, loaded: true } : empty;
  });
  // The list asked for, so a page arriving for another (the map changed) is dropped
  const keyRef = useRef(key);
  useEffect(() => {
    keyRef.current = key;
  }, [key]);

  useEffect(() => {
    if (!enabled || !key) return undefined;
    const kept = recall(key);
    if (kept) {
      setState({ ...kept, loading: false, error: null, loaded: true });
      return undefined;
    }
    let live = true;
    setState((current) => ({ ...current, loading: true, error: null }));
    const filter = landmarkId ? { landmark: landmarkId } : { country };
    ask(key, () => getPhotoPage({ mapId, ...filter, limit: PAGE, display: true }), asList).then(
      (list) => {
        if (live) setState({ ...list, loading: false, error: null, loaded: true });
      },
      (err) => {
        if (live) setState({ ...empty, error: err?.friendlyMessage || 'The photos couldn’t be loaded.' });
      },
    );
    return () => {
      live = false;
    };
  }, [enabled, key, mapId, landmarkId, country]);

  const loadingMoreRef = useRef(false);
  const loadMore = useCallback(async () => {
    const asked = keyRef.current;
    if (!asked || !state.nextCursor || loadingMoreRef.current) return;
    loadingMoreRef.current = true;
    try {
      const filter = landmarkId ? { landmark: landmarkId } : { country };
      const page = await getPhotoPage({ mapId, ...filter, limit: PAGE, display: true, cursor: state.nextCursor });
      if (keyRef.current !== asked) return;
      const next = { photos: [...state.photos, ...(page.photos || [])], nextCursor: page.nextCursor || null };
      remember(asked, next);
      setState({ ...next, loading: false, error: null, loaded: true });
    } catch {
      // The viewer keeps what it has; the next step near the end asks again
    } finally {
      loadingMoreRef.current = false;
    }
  }, [mapId, landmarkId, country, state.nextCursor, state.photos]);

  return { ...state, loadMore };
}
