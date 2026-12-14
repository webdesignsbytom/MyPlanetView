// The map you last had open on the map page (or chose in the passport), per signed-in user,
// in this browser: the site bar's "Passport" opens its passport first (14 Dec 2026, the user's
// wish: "if i have a map selected from the map page, that should be the passport that shows
// up first"). Only ever a hint: the map list decides whether it's still yours to open.
import { getStoredItem, setStoredItem } from '@/utils/functions/safeStorage';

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
