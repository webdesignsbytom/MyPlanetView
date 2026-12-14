// A map's saved slideshows (GET /maps/:mapId/photo-shows: `{ shows, limit, plan }`, its
// editors') in the panel cache (utils/data/panelCache.js), so the share dialog and the photo
// album's "Saved slideshows" open with them at once (14 Dec 2026, the user's wish: the share
// dialog showed a spinner for them; the data should have loaded with the map). The map page
// fetches them behind its loading screen; MapShowsSection shows the kept copy and keeps it
// current after each change, and the show maker adds each one it saves. Its own module, so the
// map page can prefetch without loading the dialogs' code.
import { getMapPhotoShows } from '@/api/photoShowsApi';
import { prefetch, recall, remember } from '@/utils/data/panelCache';

export const showsKey = (mapId) => `photo-shows:${mapId}`;

/** Fetch the map's slideshows now and keep them, unless a fresh copy is here already. Settles, never rejects. */
export const preloadPhotoShows = (mapId) => prefetch(showsKey(mapId), () => getMapPhotoShows(mapId));

/** The map's slideshows as kept (`{ shows, limit, plan }`), or null. */
export const keptPhotoShows = (mapId) => recall(showsKey(mapId));

/** Keep this answer (or the list as it stands after a change). */
export const keepPhotoShows = (mapId, reply) => remember(showsKey(mapId), reply);

/** One just saved goes first (the list is newest first), when the map's list is kept. */
export function addKeptPhotoShow(mapId, show) {
  const kept = keptPhotoShows(mapId);
  if (!kept || !show) return;
  keepPhotoShows(mapId, { ...kept, shows: [show, ...(kept.shows || []).filter((s) => s.id !== show.id)] });
}
