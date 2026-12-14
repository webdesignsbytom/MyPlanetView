import { useCallback, useEffect, useRef, useState } from 'react';
// Api
import { addBucketItem, createMoment, deleteBucketItem, deleteMoment, getBucketList, reorderBucketList, updateBucketItem } from '@/api/travelApi';
// Utils
import { FOR_THE_VISIT, inFlight, prefetch, recall, remember } from '@/utils/data/panelCache';
import { bucketProgress } from '@/utils/bucketList/bucketRules';
import { trackBucketTicked } from '@/utils/analytics/siteActions';

// Kept for the visit in the panel cache, as the other panels' data: the map page fetches it
// behind its loading screen, so the panel opens with it, and your own map's is fetched in the
// background once you're signed in (useSignedInPreloads), so the bucket list page opens with
// it too. Any copy from this visit shows (14 Dec 2026, the user's wish: no spinner every time
// it opens), and is asked for again quietly
const bucketKey = (mapId) => `bucket-list:${mapId}`;

/** A map's bucket list fetched and kept (the map page, behind its loading screen). Settles, never rejects. */
export const preloadBucketList = (mapId) => (mapId ? prefetch(bucketKey(mapId), () => getBucketList(mapId)) : null);

const EMPTY = Object.freeze({ map: null, items: [], progress: { items: 0, done: 0 } });
const listOf = (reply) => ({ map: reply?.map ?? null, items: reply?.items ?? [], progress: reply?.progress ?? bucketProgress(reply?.items ?? []) });

/**
 * A map's bucket list (docs/API.md "Bucket list"; 10 Dec 2026, the user's wish): its items in
 * the list's order, each with its tick (`moment`: when, where, who and the photos; null for an
 * item not done, or one done but hidden from this viewer), `progress` `{ items, done }`, and
 * `map` (`{ id, name, splitUk, canEdit }`: the map it's on, for the list's own page).
 * Shown at once from the visit's copy, and asked again quietly every time it opens: a tick can
 * change or go from a country's moments, the timeline or the trip page meanwhile.
 *
 * - `add(body)`, `update(itemId, body)`, `remove(itemId)`: the list's items (editors).
 * - `move(itemId, step)`: up (−1) or down (1) the list, at once, then saved (read again if refused).
 * - `tick(itemId, body)`: ticked off, as a moment of its own (POST /maps/:mapId/moments with
 *   `bucketItemId`), then the list read again. -> `{ moment, item, progress }`
 * - `untick(itemId)`: its tick deleted (the photos stay on the map).
 * - `reload()`: asked again quietly (a tick changed in the moment form).
 */
export default function useBucketList(mapId, { enabled = true } = {}) {
  const [state, setState] = useState(() => {
    const kept = enabled && mapId ? recall(bucketKey(mapId), FOR_THE_VISIT) : null;
    return kept ? { ...listOf(kept), loading: false, error: null } : { ...EMPTY, loading: Boolean(enabled && mapId), error: null };
  });
  // Only the newest request's answer counts
  const runRef = useRef(0);

  const show = useCallback(
    (reply, run) => {
      const list = listOf(reply);
      remember(bucketKey(mapId), list);
      if (run === undefined || run === runRef.current) setState({ ...list, loading: false, error: null });
      return list;
    },
    [mapId],
  );

  const reload = useCallback(async () => {
    if (!mapId) return EMPTY;
    const run = ++runRef.current;
    try {
      return show(await getBucketList(mapId), run);
    } catch (err) {
      if (run === runRef.current) setState((prev) => ({ ...prev, loading: false, error: err?.friendlyMessage || 'The bucket list couldn’t be loaded.' }));
      return null;
    }
  }, [mapId, show]);

  useEffect(() => {
    if (!enabled || !mapId) return undefined;
    const run = ++runRef.current;
    const key = bucketKey(mapId);
    const kept = recall(key, FOR_THE_VISIT);
    if (kept) {
      setState({ ...listOf(kept), loading: false, error: null });
      // The copy shows at once (no spinner); the answer replaces it, a failure leaves it
      (inFlight(key) || getBucketList(mapId)).then(
        (reply) => show(reply, run),
        () => {},
      );
    } else {
      setState({ ...EMPTY, loading: true, error: null });
      (inFlight(key) || getBucketList(mapId)).then(
        (reply) => show(reply, run),
        (err) => {
          if (run === runRef.current) setState({ ...EMPTY, loading: false, error: err?.friendlyMessage || 'The bucket list couldn’t be loaded.' });
        },
      );
    }
    return () => {
      runRef.current += 1;
    };
  }, [mapId, enabled, show]);

  // A change of our own: the list as it now stands, kept for the visit
  const change = useCallback(
    (update) => {
      runRef.current += 1;
      setState((prev) => {
        const items = update(prev.items);
        const list = { map: prev.map, items, progress: bucketProgress(items) };
        remember(bucketKey(mapId), list);
        return { ...list, loading: false, error: null };
      });
    },
    [mapId],
  );

  const add = useCallback(
    async (body) => {
      const { item } = await addBucketItem(mapId, body);
      change((items) => [...items, item]);
      return item;
    },
    [mapId, change],
  );

  const update = useCallback(
    async (itemId, body) => {
      const { item } = await updateBucketItem(mapId, itemId, body);
      change((items) => items.map((it) => (it.id === itemId ? item : it)));
      return item;
    },
    [mapId, change],
  );

  const remove = useCallback(
    async (itemId) => {
      await deleteBucketItem(mapId, itemId);
      change((items) => items.filter((it) => it.id !== itemId));
    },
    [mapId, change],
  );

  const itemsRef = useRef(state.items);
  useEffect(() => {
    itemsRef.current = state.items;
  }, [state.items]);

  const move = useCallback(
    async (itemId, step) => {
      const items = itemsRef.current;
      const from = items.findIndex((it) => it.id === itemId);
      const to = from + step;
      if (from < 0 || to < 0 || to >= items.length) return;
      const next = [...items];
      const [moved] = next.splice(from, 1);
      next.splice(to, 0, moved);
      change(() => next);
      try {
        await reorderBucketList(
          mapId,
          next.map((it) => it.id),
        );
      } catch (err) {
        await reload();
        throw err;
      }
    },
    [mapId, change, reload],
  );

  const tick = useCallback(
    async (itemId, body) => {
      const { moment } = await createMoment(mapId, { ...body, bucketItemId: itemId });
      const list = await reload();
      const item = list?.items.find((it) => it.id === itemId) ?? null;
      // Counted for analytics: the list's numbers only, never which thing
      trackBucketTicked(list?.progress ?? {});
      return { moment, item, progress: list?.progress ?? null };
    },
    [mapId, reload],
  );

  const untick = useCallback(
    async (itemId) => {
      const momentId = itemsRef.current.find((it) => it.id === itemId)?.moment?.id;
      if (!momentId) return;
      await deleteMoment(momentId);
      change((items) => items.map((it) => (it.id === itemId ? { ...it, done: false, moment: null } : it)));
      reload();
    },
    [change, reload],
  );

  return { ...state, reload, add, update, remove, move, tick, untick };
}
