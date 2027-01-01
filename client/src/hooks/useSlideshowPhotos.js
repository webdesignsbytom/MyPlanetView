import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
// Api
import { getPhotoPage } from '@/api/travelApi';
import { getPhotoShowPage } from '@/api/photoShowsApi';
// Utils
import { SLIDE_PAGE_SIZE, chosenShowOrder } from '@/utils/photos/slideshow';

const START = { photos: [], nextCursor: null, total: null, loading: true, error: null, complete: false, stale: false };
// A video plays only once Mux has converted it (docs/API.md "Videos"): its editors'
// lists also hold ones still converting, or failed, with nothing to play, so the show skips them
const playable = (photo) => photo.kind !== 'VIDEO' || Boolean(photo.videoUrl);

/**
 * The photos a slideshow plays (docs/API.md, "Slideshows"): a map's (`mapId`), a trip's
 * (`tripId`) or a share link's (`shareCode`), optionally one `country`'s, oldest taken
 * first (`order: 'taken'`) or shuffled by `seed` (`order: 'shuffle'`), each with its
 * display copy, a page at a time. A shared slideshow's (`showCode`, docs/API.md "Photo
 * slideshows") plays in its own order where the others play oldest first. `shotFrom` and
 * `shotTo` (days, `shotTo` not included) keep the photos shot between them (a year's look
 * back; 8 Dec 2026). `search` narrows it as the album's search does ("Play these": a tag, words,
 * a landmark, a year's days, a moment's kind, a One Shot). `run` starts it again from the first page. `stale`: the
 * server no longer had the last photo in its shuffled order (deleted or hidden meanwhile),
 * so the show has to start again. `photos` (the photo album's chosen photos, "Play these"; 17 Dec
 * 2026) plays just those, as they are (each with its display copy), nothing fetched. `total`: how many
 * the whole show holds, from its first page (null when the reply doesn't say), for its middle advert.
 */
export default function useSlideshowPhotos({ mapId, tripId, shareCode, showCode, country, shotFrom, shotTo, search = null, photos = null, order, seed, run = 0 }) {
  // The album's search ("Play these"; docs/API.md "Photo tags and search"), as text so a new
  // object with the same parts is the same show
  const searchText = search ? JSON.stringify(search) : '';
  const [state, setState] = useState(START);
  const generationRef = useRef(0);

  const fetchPage = useCallback(
    async (cursor) => {
      const generation = generationRef.current;
      setState((prev) => ({ ...prev, loading: true, error: null }));
      try {
        const page = showCode
          ? await getPhotoShowPage(showCode, { order: order === 'shuffle' ? 'shuffle' : 'show', seed, cursor, limit: SLIDE_PAGE_SIZE })
          : await getPhotoPage({
              mapId,
              tripId,
              shareCode,
              country,
              shotFrom,
              shotTo,
              ...(searchText ? JSON.parse(searchText) : {}),
              order,
              seed,
              display: true,
              limit: SLIDE_PAGE_SIZE,
              cursor,
            });
        if (generation !== generationRef.current) return;
        const photos = (page.photos || []).filter(playable);
        setState((prev) => ({
          ...prev,
          photos: cursor ? [...prev.photos, ...photos] : photos,
          nextCursor: page.nextCursor || null,
          total: cursor ? prev.total : Number.isInteger(page.total) ? page.total : null,
          complete: !page.nextCursor,
          loading: false,
        }));
      } catch (err) {
        if (generation !== generationRef.current) return;
        const stale = Boolean(cursor) && order === 'shuffle' && err.response?.status === 400;
        setState((prev) => ({ ...prev, loading: false, stale, error: stale ? null : err.friendlyMessage || 'The photos could not be loaded.' }));
      }
    },
    [mapId, tripId, shareCode, showCode, country, shotFrom, shotTo, searchText, order, seed],
  );

  const chosen = Boolean(photos);
  useEffect(() => {
    generationRef.current += 1;
    if (chosen) return;
    setState(START);
    fetchPage(null);
  }, [fetchPage, run, chosen]);

  const { nextCursor, loading } = state;
  const loadMore = useCallback(() => {
    if (nextCursor && !loading) fetchPage(nextCursor);
  }, [nextCursor, loading, fetchPage]);

  // The photos chosen in the album: all here already, in date order or shuffled
  const chosenList = useMemo(() => (photos ? chosenShowOrder(photos.filter(playable), { order, seed }) : null), [photos, order, seed]);
  const noMore = useCallback(() => {}, []);
  if (chosenList) return { photos: chosenList, nextCursor: null, total: chosenList.length, loading: false, error: null, complete: true, stale: false, loadMore: noMore };

  return { ...state, loadMore };
}
