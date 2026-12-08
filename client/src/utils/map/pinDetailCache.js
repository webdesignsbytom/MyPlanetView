// Every pin on a map with its visits, kept for the visit (8 Dec 2026, the user's wish: a pin
// opened on a country's own map loaded every time; the map page loads the person's travels
// behind its loading screen, so the rest of the map rarely has anything to load). One request
// for them all (GET …/pin-details, docs/API.md "Country maps"), each pin kept under its own key
// in the panel cache (utils/data/panelCache.js: in memory, shown for 20 minutes, cleared on
// signing in or out). PinPanel shows a kept pin at once and asks for it again quietly; every
// change keeps the pin it answers with. `where` is `{ mapId }` or `{ shareCode }`.
import { getPin, getPinDetails } from '@/api/travelApi';
import { forget, inFlight, prefetch, recall, remember } from '@/utils/data/panelCache';

const whereKey = ({ mapId = null, shareCode = null } = {}) => (shareCode ? `share:${shareCode}` : `map:${mapId}`);
const pinKey = (where, pinId) => `pin:${whereKey(where)}:${pinId}`;
const allKey = (where) => `pin-details:${whereKey(where)}`;

// Each pin's last change here, by a counter: the batch, asked for before it, never replaces it
let clock = 0;
const changedAt = new Map();

/** A pin kept for this visit, with its visits, or null. */
export const keptPin = (where, pinId) => recall(pinKey(where, pinId));

/** A pin as it now is (a change's answer, a new pin), kept. */
export function rememberPin(where, pin) {
  const key = pinKey(where, pin.id);
  changedAt.set(key, ++clock);
  remember(key, pin);
}

/** A deleted pin, no longer kept. */
export function forgetPin(where, pinId) {
  const key = pinKey(where, pinId);
  changedAt.set(key, ++clock);
  forget(key);
}

/**
 * Every pin on the map with its visits, fetched in one request and kept, unless they were in the
 * last 20 minutes or are on their way. Settles, never rejects.
 */
export function preloadPinDetails(where) {
  return prefetch(allKey(where), async () => {
    const asked = clock;
    const { pins = [] } = await getPinDetails(where);
    for (const pin of pins) {
      const key = pinKey(where, pin.id);
      if ((changedAt.get(key) ?? 0) <= asked) remember(key, pin);
    }
    return true;
  });
}

/**
 * A pin asked for afresh and kept; if it was changed here while on its way, the change is newer
 * and is what's given. Rejects as getPin does.
 */
export async function fetchPin(where, pinId) {
  const asked = clock;
  const { pin } = await getPin(where, pinId);
  if ((changedAt.get(pinKey(where, pinId)) ?? 0) > asked) return keptPin(where, pinId) ?? pin;
  rememberPin(where, pin);
  return pin;
}

/**
 * A pin: the one on its way with the rest (waited for rather than asking twice), else asked for
 * alone (fetchPin). Rejects as getPin does.
 */
export async function loadPin(where, pinId) {
  const batch = inFlight(allKey(where));
  if (batch) {
    await batch.catch(() => {});
    const arrived = keptPin(where, pinId);
    if (arrived) return arrived;
  }
  return fetchPin(where, pinId);
}
