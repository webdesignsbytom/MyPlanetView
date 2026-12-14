import { useEffect, useState } from 'react';
import { useLocation } from 'react-router-dom';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Utils
import { getStoredItem, setStoredItem } from '@/utils/functions/safeStorage';
import { myMaps } from '@/utils/map/mapListCache';
import { mapErrorReason } from '@/utils/map/mapErrorReason';

// Which map was opened as yours last time, for this user: it starts loading at once, while
// the map list confirms it (or picks another)
const DEFAULT_MAP_KEY = 'mpv:defaultMap';

/** The map that's yours from the map list: your default map, else the first you own, else the first you can open. */
export const pickDefaultMap = (list) =>
  list.find((m) => m.isDefault && m.role === 'OWNER') || list.find((m) => m.role === 'OWNER') || list[0] || null;

/** Noted as yours for next time (this user's), so a page about it starts loading it at once. */
export const rememberDefaultMap = (userId, mapId) => setStoredItem(DEFAULT_MAP_KEY, JSON.stringify({ userId, mapId }));

function rememberedDefault(userId) {
  try {
    const saved = JSON.parse(getStoredItem(DEFAULT_MAP_KEY) || 'null');
    return userId && saved?.userId === userId && typeof saved.mapId === 'string' ? saved.mapId : null;
  } catch {
    return null;
  }
}

/**
 * Your own map, for the pages with no map in their address: /map and /passport (3 Dec 2026,
 * the user's wish: the site bar's "Passport"). Your default map, else the first you own, else
 * the first you can open; the one remembered from last time to start with, checked against the
 * map list. Each visit asks again (after handing your default map to someone, it's a new one).
 * `enabled` false (a map's own address) reads nothing.
 * Returns `mapId` (null until known), `confirmed` (the list has answered), `error` (the list
 * couldn't be read), `errorReason` (why, for the map page's screen: utils/map/mapErrorReason.js)
 * and `noMap` (you have none).
 */
export default function useDefaultMap(enabled) {
  const { key: visitKey } = useLocation();
  const { user } = useAuth();
  const userId = user?.id || null;
  const [mapId, setMapId] = useState(() => (enabled ? rememberedDefault(userId) : null));
  const [confirmed, setConfirmed] = useState(false);
  const [error, setError] = useState(null);
  const [errorReason, setErrorReason] = useState(null);
  const [noMap, setNoMap] = useState(false);

  useEffect(() => {
    if (!enabled) return undefined;
    let cancelled = false;
    myMaps
      .load(userId)
      .then((list) => {
        if (cancelled) return;
        const pick = pickDefaultMap(list);
        if (pick) {
          setMapId(pick.id);
          rememberDefaultMap(userId, pick.id);
        } else setNoMap(true);
        setConfirmed(true);
      })
      .catch((err) => {
        if (cancelled) return;
        setError(err.friendlyMessage || 'Your maps could not be loaded.');
        setErrorReason(mapErrorReason(err));
      });
    return () => {
      cancelled = true;
    };
  }, [enabled, userId, visitKey]);

  return { mapId: enabled ? mapId : null, confirmed, error, errorReason, noMap };
}
