// The map you last had open (on the map page, chosen in the passport, or a map's own passport,
// bucket list or scrapbook), per signed-in user, in this browser: every page with no map in its
// address opens it first (14 Dec 2026, the user's wish: "if i have a map selected from the map
// page, that should be the passport that shows up first"; 16 Dec 2026, the map page, the bucket
// list and the scrapbook too: "Once a map is selected we need to make sure its the one used site
// wide"; hooks/useDefaultMap.js pickYourMap). Only ever a hint: the map list decides whether
// it's still yours to open.
import { getStoredItem, removeStoredItem, setStoredItem } from '@/utils/functions/safeStorage';

export const LAST_MAP_KEY = 'mpv:lastMap';

/** Notes `mapId` as the map `userId` last had open. */
export function rememberLastMap(userId, mapId) {
  if (!userId || typeof mapId !== 'string' || !mapId) return;
  setStoredItem(LAST_MAP_KEY, JSON.stringify({ userId, mapId }));
}

/** The map `userId` last had open in this browser, or null (another user's, or nothing kept). */
export function lastMapOf(userId) {
  try {
    const saved = JSON.parse(getStoredItem(LAST_MAP_KEY) || 'null');
    return userId && saved?.userId === userId && typeof saved.mapId === 'string' && saved.mapId ? saved.mapId : null;
  } catch {
    return null;
  }
}

/** Forgets `mapId` as the last map open, when it is (it was deleted, left or handed on), so the
 * next page with no map in its address opens your main map instead of starting on that one. */
export function forgetLastMap(mapId) {
  try {
    const saved = JSON.parse(getStoredItem(LAST_MAP_KEY) || 'null');
    if (mapId && saved?.mapId === mapId) removeStoredItem(LAST_MAP_KEY);
  } catch {
    removeStoredItem(LAST_MAP_KEY);
  }
}
