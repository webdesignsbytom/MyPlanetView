// The data behind the map's panels, kept for this visit (17 Nov 2026, the user's wish: a
// panel should open at once, not wait for the database). A panel opened again, or opened
// after the map page fetched its data in the background, shows what's here straight away
// while a fresh copy loads behind it. In memory only, so a reload starts afresh, and
// cleared whenever someone signs in or out (AuthProvider), so one account never sees
// another's. An entry is { value, at } once it has arrived, plus { promise } while a fresh
// copy is on its way (the old value stays showable meanwhile).
import { MINUTE_MS } from '../functions/time.js';

const entries = new Map();

// Old enough to show while a fresh copy loads; a photo's signed links (signed at the start
// of an hour, valid for two) outlast it
const SHOW_FOR_MS = 20 * MINUTE_MS;
// Recent enough that a background fetch isn't worth making again: as long as it's shown (a
// panel opened refreshes its own list quietly anyway). It was a minute, so coming back to
// the map after one fetched every country's lists again (19 Nov 2026, the audit)
const FRESH_MS = SHOW_FOR_MS;
// For a page's own list that's asked again quietly every time it opens (your challenges, the
// bucket list): any copy from this visit beats a spinner (14 Dec 2026, the user's wish: "i
// dont get a loading spinner every time i open the page, but it should silently check for
// updates"). The bucket list's photo links outlast an hour; an older copy's are replaced
// as the fresh one arrives, a moment later
export const FOR_THE_VISIT = Infinity;

/** Keep `value` under `key` (a list as it stands, a reply). */
export function remember(key, value) {
  const entry = entries.get(key);
  entries.set(key, { value, at: Date.now(), promise: entry?.promise });
}

/** What's kept under `key`, if it's recent enough to show (`showForMs`: 20 minutes, or FOR_THE_VISIT); else null. */
export function recall(key, showForMs = SHOW_FOR_MS) {
  const entry = entries.get(key);
  return entry && 'value' in entry && Date.now() - entry.at < showForMs ? entry.value : null;
}

/** A fetch for `key` already on its way (a prefetch), to wait for instead of asking twice. */
export const inFlight = (key) => entries.get(key)?.promise || null;

// How long the server's answer counts as just given: a list or panel opening this soon after it
// arrived shows it and doesn't ask again (2 Jan 2027, the browser test run's finding 3, "we don't
// want to double call apis": the map page's preload of the unplaced photos, and the challenges
// fetched once signed in, were each asked for again a moment later as the map's own hooks
// mounted and checked quietly for changes, which a second-old answer can't have missed)
export const JUST_ANSWERED_MS = 10 * 1000;

/**
 * Whether what's kept under `key` is the server's answer from the last `withinMs` (10 seconds),
 * unchanged here since (`remember` counts as a change) and with no fresh fetch on its way. For a
 * quiet check as something opens, never after a change of our own (that asks again whatever).
 */
export function justAnswered(key, withinMs = JUST_ANSWERED_MS) {
  const entry = entries.get(key);
  return Boolean(entry && 'value' in entry && !entry.promise && entry.answeredAt && Date.now() - entry.answeredAt < withinMs);
}

/**
 * Fetch `key` now and keep the answer, unless a fresh copy is here or one is on its way.
 * `toValue` turns the reply into what's kept (a list's first page into its list shape).
 * Returns a promise that settles (never rejects) once that's done, so a caller can pace
 * a run of them.
 */
export function prefetch(key, fetcher, toValue = (reply) => reply) {
  const entry = entries.get(key);
  if (entry?.promise) return entry.promise.then(settled, settled);
  if (entry && 'value' in entry && Date.now() - entry.at < FRESH_MS) return Promise.resolve();
  const promise = fetcher();
  track(key, promise, toValue);
  return promise.then(settled, settled);
}

/**
 * The newest copy of `key`: the fetch already on its way, else a new one, kept as it arrives
 * (a page asking quietly behind the copy it shows). Resolves to the kept shape,
 * `toValue(reply)`; rejects on a failure, leaving the old copy as it was.
 */
export function ask(key, fetcher, toValue = (reply) => reply) {
  let promise = inFlight(key);
  if (!promise) {
    promise = start(fetcher);
    track(key, promise, toValue);
  }
  return promise.then(toValue);
}

/**
 * Fetch `key` again now, whatever is kept or on its way: after a change of our own, when an
 * answer on its way may be from before it. Settles (never rejects); the old copy stays
 * showable meanwhile.
 */
export function refetch(key, fetcher, toValue = (reply) => reply) {
  const promise = start(fetcher);
  track(key, promise, toValue);
  return promise.then(settled, settled);
}

// A fetch begun, always as a promise: one that throws as it starts is a failed fetch
function start(fetcher) {
  try {
    return Promise.resolve(fetcher());
  } catch (err) {
    return Promise.reject(err);
  }
}

/**
 * Several keys fetched in one request (every country ticket's lists: getCountryLists).
 * `wanted` is `[{ key, pick, toValue }]`: `fetchAll(todo)` makes the request for those not
 * fresh or already on their way, `pick(reply)` is a key's own part of it (what its single
 * fetch would have answered; nothing there counts as a failure), kept as `toValue(part)`.
 * Each key waits on the shared request as a prefetch does (inFlight). Settles (never
 * rejects) once done: to true, or false when the shared request failed.
 */
export function prefetchMany(wanted, fetchAll) {
  const now = Date.now();
  const todo = wanted.filter(({ key }) => {
    const entry = entries.get(key);
    return !entry?.promise && !(entry && 'value' in entry && now - entry.at < FRESH_MS);
  });
  if (!todo.length) return Promise.resolve(true);
  const request = fetchAll(todo);
  for (const { key, pick, toValue = (reply) => reply } of todo) {
    const promise = request.then((reply) => {
      const part = pick(reply);
      if (!part) throw new Error('Not in the reply');
      return part;
    });
    track(key, promise, toValue);
  }
  return request.then(() => true, () => false);
}

// A fetch for `key` on its way: kept with the entry (inFlight), then its answer kept, or on
// a failure the old value left as it was
function track(key, promise, toValue) {
  entries.set(key, { ...entries.get(key), promise });
  promise.then(
    (reply) => {
      if (entries.get(key)?.promise !== promise) return;
      const now = Date.now();
      // `answeredAt`: when the server said it (justAnswered); `remember` leaves it out
      entries.set(key, { value: toValue(reply), at: now, answeredAt: now });
    },
    () => {
      // A failure is reported by the panel, when it asks for itself
      const now = entries.get(key);
      if (now?.promise !== promise) return;
      if ('value' in now) entries.set(key, { value: now.value, at: now.at });
      else entries.delete(key);
    },
  );
}

const settled = () => undefined;

/**
 * Keep `value` under `key` unless something is kept or on its way there already: a list the
 * map's own counts say is empty (a country with no photos or moments), so its panel opens
 * at once without asking. The panel still refreshes it quietly when it opens.
 */
export function rememberIfMissing(key, value) {
  if (!recall(key) && !inFlight(key)) remember(key, value);
}

/** Drop what's kept under `key`, and any fetch on its way there (its answer isn't kept). */
export function forget(key) {
  entries.delete(key);
}

// Whether `key` names `id` whole: each key holds its ids between quotes, colons or its ends
// (`photos:["<map>",…]`, `photo-groups:map:<map>`, `pin:map:<map>:<pin>`), and an id is a UUID,
// so one id never matches inside a longer one
const namesId = (key, id) => {
  let at = key.indexOf(id);
  while (at !== -1) {
    const before = at === 0 ? '' : key[at - 1];
    const after = key[at + id.length] ?? '';
    if (!/[\w-]/.test(before) && !/[\w-]/.test(after)) return true;
    at = key.indexOf(id, at + 1);
  }
  return false;
};

/**
 * Drop everything kept about one map, and any fetch on its way there: every key that names
 * `mapId` or one of `tripIds` (its album, country tickets, folders, tags, timeline, trips, pins,
 * badges' stories, slideshows; a trip page's own lists). For a page that changes a map away
 * from the map page (1 Jan 2027, the browser test run's finding 31: after /scan uploaded 3
 * photos, "Open the map" showed the album's old 6 and the Netherlands' ticket "No photos from
 * Netherlands yet": the copies kept from before the scan were within their 20 minutes, so the
 * map's loading screen didn't ask again and the panels opened with them). With them gone, the map
 * page fetches them afresh behind its loading screen; other maps keep theirs.
 */
export function forgetMap(mapId, tripIds = []) {
  const ids = [mapId, ...tripIds].filter(Boolean).map(String);
  if (!ids.length) return;
  for (const key of [...entries.keys()]) {
    if (ids.some((id) => namesId(key, id))) entries.delete(key);
  }
}

/** Everything goes (signing in or out). */
export function clearPanelCache() {
  entries.clear();
}
