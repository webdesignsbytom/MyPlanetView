import { useCallback, useEffect, useRef, useState } from 'react';
// Api
import { getMapThemes } from '@/api/themesApi';
// Utils
import { inFlight, prefetch, recall, remember } from '@/utils/data/panelCache';

// Kept for the visit in the panel cache (8 Dec 2026, the user's wish: the badges and goals
// panel, where they show, loaded them every time it opened)
const themesKey = ({ mapId = null, shareCode = null }) => `map-themes:${shareCode ? `share:${shareCode}` : `map:${mapId}`}`;

/** A map's themes fetched and kept (the map page, behind its loading screen). Settles, never rejects. */
export const preloadMapThemes = (where) => prefetch(themesKey(where), () => getMapThemes(where));

/**
 * A map's monthly themes (docs/API.md, "Photo themes"): `{ current, albums, entriesPerMap }`
 * from GET /maps/:mapId/themes, or through a map's share link. `reload()` asks again
 * without the loading state (after photos are entered or taken out).
 * Kept for the visit (preloadMapThemes, the map page's loading): shown at once, fetched again
 * quietly only once more than 20 minutes old.
 * -> `{ themes, loading, error, reload }`
 */
export default function useMapThemes({ mapId = null, shareCode = null, enabled = true }) {
  const [state, setState] = useState(() => {
    const kept = enabled && (mapId || shareCode) ? recall(themesKey({ mapId, shareCode })) : null;
    return kept ? { themes: kept, loading: false, error: null } : { themes: null, loading: Boolean(enabled), error: null };
  });
  // Every request is numbered and only the newest one's answer counts: a reload still on its
  // way when the map changes never lands on the next map (19 Nov 2026, the audit)
  const runRef = useRef(0);

  const load = useCallback(() => {
    const run = ++runRef.current;
    return getMapThemes({ mapId, shareCode }).then(
      (themes) => {
        remember(themesKey({ mapId, shareCode }), themes);
        if (run === runRef.current) setState({ themes, loading: false, error: null });
      },
      (err) => {
        if (run === runRef.current) setState((prev) => ({ ...prev, loading: false, error: err.friendlyMessage || 'The monthly theme could not be loaded.' }));
      },
    );
  }, [mapId, shareCode]);

  useEffect(() => {
    if (!enabled || (!mapId && !shareCode)) return undefined;
    const run = ++runRef.current;
    const where = { mapId, shareCode };
    const key = themesKey(where);
    const kept = recall(key);
    if (kept) {
      // Shown at once; asked again, quietly, only once it's no longer fresh
      setState({ themes: kept, loading: false, error: null });
      prefetch(key, () => getMapThemes(where)).then(() => {
        const now = recall(key);
        if (now && run === runRef.current) setState({ themes: now, loading: false, error: null });
      });
      return () => {
        runRef.current += 1;
      };
    }
    setState((prev) => ({ ...prev, loading: true, error: null }));
    // The map page's fetch on its way, else one of its own
    (inFlight(key) || getMapThemes(where)).then(
      (themes) => {
        remember(key, themes);
        if (run === runRef.current) setState({ themes, loading: false, error: null });
      },
      (err) => {
        if (run === runRef.current) setState({ themes: null, loading: false, error: err.friendlyMessage || 'The monthly theme could not be loaded.' });
      },
    );
    return () => {
      runRef.current += 1;
    };
  }, [mapId, shareCode, enabled]);

  return { ...state, reload: load };
}
