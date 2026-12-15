import { useCallback, useEffect, useRef, useState } from 'react';
// Api
import { getPhoto, getPhotoPage, movePhoto as movePhotoRequest } from '@/api/travelApi';
// Utils
import { inFlight, prefetch, recall, remember, rememberIfMissing } from '@/utils/data/panelCache';

// The list with `photoId` moved to straight after `afterId` (first when it's null)
const placeAfter = (list, photoId, afterId) => {
  const moving = list.find((p) => p.id === photoId);
  if (!moving) return list;
  const rest = list.filter((p) => p.id !== photoId);
  const at = afterId ? rest.findIndex((p) => p.id === afterId) + 1 : 0;
  return [...rest.slice(0, at), moving, ...rest.slice(at)];
};

// Videos Cloudflare is still converting (editors only; docs/API.md "Videos"): each is
// asked about again (the server then asks Stream) after these waits, then every last one,
// for as long as the list is open and the tab is showing, up to VIDEO_CHECK_FOR_MS.
const VIDEO_CHECK_WAITS_MS = [5000, 10000, 20000, 30000];
const VIDEO_CHECK_FOR_MS = 20 * 60 * 1000;
const isProcessingVideo = (photo) => photo.kind === 'VIDEO' && photo.videoState === 'PROCESSING';

// `display` is part of the key: a page fetched without the screen-sized copies (the hover
// postcards' early page) must never stand in for one that wants them (the photo album). So is
// `order`: the album's "By date taken" (`recent`) is another list than "Newest added" (15 Dec
// 2026; the gallery's order, no `order`, keeps the key it had)
// So is the album's search (`search`: a tag, words, a landmark, a year's days, a moment's kind,
// a One Shot; 15 Dec 2026), each part in a fixed order
const SEARCH_KEYS = ['tag', 'q', 'landmark', 'shotFrom', 'shotTo', 'momentKind', 'oneShot'];
const searchParts = (search) => (search ? SEARCH_KEYS.filter((key) => search[key]).map((key) => [key, search[key]]) : []);
const keyOf = ({ mapId, tripId, shareCode, country, unplaced = false, limit = 30, display = false, order = null, search = null }) =>
  JSON.stringify([
    mapId || null,
    tripId || null,
    shareCode || null,
    country || null,
    Boolean(unplaced),
    limit,
    Boolean(display),
    ...(order ? [order] : []),
    ...(searchParts(search).length ? [searchParts(search)] : []),
  ]);
// What getPhotoPage is asked for: the list's filters, the search's spread among them
const requestOf = ({ search = null, ...filters }) => ({ ...filters, ...Object.fromEntries(searchParts(search)) });

// A list's place in the panel cache (utils/data/panelCache.js): the photos it had and where
// its next page starts, kept as the list changes, so it opens again at once
const cacheKey = (filters) => `photos:${keyOf(filters)}`;
const asList = (page) => ({ photos: page.photos || [], nextCursor: page.nextCursor || null });

/**
 * Start fetching a list's first page now and keep it (the map page, alongside the map and
 * once it has drawn; a country hovered): the usePhotoPage with the same filters shows it at
 * once, or waits for it if it's still on its way.
 */
export function preloadPhotoPage(filters) {
  return prefetch(cacheKey(filters), () => getPhotoPage({ ...requestOf(filters), cursor: undefined }), asList);
}

/**
 * A list's place in the panel cache, for a fetch that brings several lists at once
 * (panelCache prefetchMany): `{ key, toValue }`.
 */
export const photoPageCacheEntry = (filters) => ({ key: cacheKey(filters), toValue: asList });

/** A list the map's counts say has no photos: kept empty, so it opens without a spinner. */
export function rememberEmptyPhotoPage(filters) {
  rememberIfMissing(cacheKey(filters), { photos: [], nextCursor: null });
}

/**
 * Photos of a map, a trip, or a share link, a page at a time, in the gallery's order
 * (a country's or a trip's as its editors arranged it; the whole map's newest first).
 * Filters: `country` (ISO code), or `unplaced` (only the photos with no country), and,
 * on a map, `tripId` (`'none'`: the photos on no trip). `display`: each photo also carries its
 * screen-sized copy (displayUrl), for a viewer that shows the list full screen (the photo
 * album). `order`: `'recent'` lists them newest taken first (the album's "By date taken");
 * none is the gallery's order. `search` narrows it (the album's search, docs/API.md "Photo tags
 * and search"): `{ tag, q, landmark, shotFrom, shotTo, momentKind, oneShot }`, any of them.
 * Nothing loads while `enabled` is false.
 */
/**
 * `refresh: false` (the photo viewer, stepping through the gallery it was opened from): a
 * list kept from before is used as it is, with no fresh first page behind it; only a list
 * that isn't kept is fetched.
 */
export default function usePhotoPage({ mapId, tripId, shareCode, country, unplaced = false, limit = 30, display = false, order = null, search = null, enabled = true, refresh = true }) {
  // The search as text, so a new object with the same parts is the same list
  const searchText = JSON.stringify(searchParts(search));
  const [photos, setPhotos] = useState([]);
  const [nextCursor, setNextCursor] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  // Bumped on every reset, so a slow reply for old filters is dropped
  const generationRef = useRef(0);
  // Whether the list on screen is a real one (fetched, or kept from before), worth keeping
  const readyRef = useRef(false);

  // `quiet`: a fresh first page behind a kept list already on screen, with no spinner and
  // no error (the kept list stays if it fails)
  const fetchPage = useCallback(
    async (cursor, quiet = false) => {
      const generation = generationRef.current;
      if (!quiet) {
        setLoading(true);
        setError(null);
      }
      try {
        const filters = { mapId, tripId, shareCode, country, unplaced, limit, display, ...(order ? { order } : {}), search: Object.fromEntries(JSON.parse(searchText)) };
        const page = await ((!cursor && inFlight(cacheKey(filters))) || getPhotoPage({ ...requestOf(filters), cursor }));
        if (generation !== generationRef.current) return;
        readyRef.current = true;
        setPhotos((prev) => (cursor ? [...prev, ...(page.photos || [])] : page.photos || []));
        setNextCursor(page.nextCursor || null);
      } catch (err) {
        if (!quiet && generation === generationRef.current) setError(err.friendlyMessage || 'Photos could not be loaded.');
      } finally {
        if (!quiet && generation === generationRef.current) setLoading(false);
      }
    },
    [mapId, tripId, shareCode, country, unplaced, limit, display, order, searchText],
  );

  // Which list is on screen. A list kept from before (panelCache) shows at once while a fresh
  // first page loads quietly behind it. Without one, loading the same list again (after a
  // change in the viewer, say) keeps it there until the new page arrives, so its thumbnails
  // stay mounted and the one the viewer was opened from can take focus back; other filters
  // start from an empty list.
  const listKeyRef = useRef(null);
  const reload = useCallback(() => {
    generationRef.current += 1;
    // A page still on its way is dropped (its generation is old), so its spinner goes with it:
    // a quiet refresh never touches `loading`, and "Load more" stayed a spinner for good
    // (19 Nov 2026, the audit). A fetch below that isn't quiet sets it again.
    setLoading(false);
    setError(null);
    const filters = { mapId, tripId, shareCode, country, unplaced, limit, display, ...(order ? { order } : {}), search: Object.fromEntries(JSON.parse(searchText)) };
    const key = enabled ? keyOf(filters) : null;
    const kept = enabled ? recall(cacheKey(filters)) : null;
    if (kept) {
      setPhotos(kept.photos);
      setNextCursor(kept.nextCursor);
    } else {
      if (key === null || key !== listKeyRef.current) setPhotos([]);
      setNextCursor(null);
    }
    listKeyRef.current = key;
    readyRef.current = Boolean(kept);
    if (enabled && !(kept && !refresh)) fetchPage(null, Boolean(kept));
  }, [enabled, refresh, fetchPage, mapId, tripId, shareCode, country, unplaced, limit, display, order, searchText]);

  useEffect(() => {
    reload();
  }, [reload]);

  // The list as it stands goes into the panel cache: after a page, a move, an edit, a delete.
  // Never from a `refresh: false` copy (the photo viewer's): it would put back a list older
  // than the panel's, or one with a photo the viewer moved to another country (the panel
  // reloads its own after a change; 19 Nov 2026, the audit)
  useEffect(() => {
    if (refresh && readyRef.current && listKeyRef.current) remember(`photos:${listKeyRef.current}`, { photos, nextCursor });
  }, [refresh, photos, nextCursor]);

  // A quiet refresh still on its way is dropped: it would replace the pages added here
  const loadMore = useCallback(() => {
    if (!nextCursor || loading) return;
    generationRef.current += 1;
    fetchPage(nextCursor);
  }, [nextCursor, loading, fetchPage]);

  // Keep the list in step after a change in the viewer, without a refetch
  const replacePhoto = useCallback((photo) => {
    setPhotos((prev) => prev.map((p) => (p.id === photo.id ? { ...p, ...photo } : p)));
  }, []);
  const removePhoto = useCallback((photoId) => {
    setPhotos((prev) => prev.filter((p) => p.id !== photoId));
  }, []);
  // New photos go first, as the server puts them
  const addPhotos = useCallback((added) => {
    setPhotos((prev) => [...added, ...prev.filter((p) => !added.some((a) => a.id === p.id))]);
  }, []);

  // A video being converted turns into a playable one (or a failed one) by itself
  const processingIds = photos.filter(isProcessingVideo).map((p) => p.id).join(',');
  useEffect(() => {
    if (!processingIds || shareCode) return undefined;
    let timer = null;
    let round = 0;
    let stopped = false;
    const started = Date.now();
    const check = async () => {
      if (document.visibilityState === 'visible') {
        const ids = processingIds.split(',');
        const answers = await Promise.allSettled(ids.map((id) => getPhoto(id)));
        if (stopped) return;
        answers.forEach((answer) => {
          const photo = answer.status === 'fulfilled' ? answer.value?.photo : null;
          if (photo && !isProcessingVideo(photo)) replacePhoto(photo);
        });
      }
      round += 1;
      if (!stopped && Date.now() - started < VIDEO_CHECK_FOR_MS) schedule();
    };
    const schedule = () => {
      timer = window.setTimeout(check, VIDEO_CHECK_WAITS_MS[Math.min(round, VIDEO_CHECK_WAITS_MS.length - 1)]);
    };
    schedule();
    return () => {
      stopped = true;
      window.clearTimeout(timer);
    };
  }, [processingIds, shareCode, replacePhoto]);

  // Rearranging (editors): the list moves at once, then the server is told. If it says
  // no, the list is loaded again, so it shows the order that was really saved; the
  // error is thrown on for the grid to show.
  const movePhoto = useCallback(
    async (photoId, afterId, gallery) => {
      setPhotos((prev) => placeAfter(prev, photoId, afterId));
      try {
        await movePhotoRequest(photoId, { gallery, afterId });
      } catch (err) {
        reload();
        throw err;
      }
    },
    [reload],
  );

  return { photos, nextCursor, loading, error, loadMore, reload, replacePhoto, removePhoto, addPhotos, movePhoto };
}
