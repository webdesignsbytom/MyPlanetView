import { useEffect, useState } from 'react';
import { useLocation } from 'react-router-dom';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Utils
import { getStoredItem, setStoredItem } from '@/utils/functions/safeStorage';
import { myMaps } from '@/utils/map/mapListCache';
import { mapErrorReason } from '@/utils/map/mapErrorReason';
import { lastMapOf } from '@/utils/map/lastMap';

// Your main map as the list last gave it, for this user: with no map last open (lastMap.js), it
// starts loading at once, while the map list confirms it (or picks another)
const DEFAULT_MAP_KEY = 'mpv:defaultMap';

/** Your main map from the map list: your default map, else the first you own, else the first you can open. */
export const pickDefaultMap = (list) =>
  list.find((m) => m.isDefault && m.role === 'OWNER') || list.find((m) => m.role === 'OWNER') || list[0] || null;

/**
 * The map the pages with no map in their address open (16 Dec 2026, the user's wish: "Once a
 * map is selected we need to make sure its the one used site wide"): the one `userId` last had
 * open (utils/map/lastMap.js) while the list still has it, else your main map (pickDefaultMap).
 */
export const pickYourMap = (list, userId) => {
  const last = lastMapOf(userId);
  return (last && list.find((m) => m.id === last)) || pickDefaultMap(list);
};

/** Noted as your main map for next time (this user's), so a page about it starts loading it at once. */
export const rememberDefaultMap = (userId, mapId) => setStoredItem(DEFAULT_MAP_KEY, JSON.stringify({ userId, mapId }));

function rememberedDefault(userId) {
  try {
    const saved = JSON.parse(getStoredItem(DEFAULT_MAP_KEY) || 'null');
    return userId && saved?.userId === userId && typeof saved.mapId === 'string' ? saved.mapId : null;
  } catch {
    return null;
  }
}

// Where a visit starts, before the list answers: the map last open, else your main map
const startingMap = (userId) => lastMapOf(userId) || rememberedDefault(userId);

/**
 * Your map, for the pages with no map in their address: /map, /passport (3 Dec 2026, the user's
 * wish: the site bar's "Passport"), /bucket-list, /scrapbook, the daily landmark's tick. The map
 * you last had open, while you can still open it (16 Dec 2026, the user's wish: one map site
 * wide), else your default map, else the first you own, else the first you can open
 * (pickYourMap); the one remembered to start with, checked against the map list. Each visit
 * asks again (after handing your default map to someone, it's a new one), and starts again
 * from the map last open: the map page stays mounted from /maps/:mapId to /map, so the map it
 * last showed is where /map starts. `enabled` false (a map's own address) reads nothing.
 * Returns `mapId` (null until known), `confirmed` (the list has answered), `error` (the list
 * couldn't be read), `errorReason` (why, for the map page's screen: utils/map/mapErrorReason.js)
 * and `noMap` (you have none).
 */
export default function useDefaultMap(enabled) {
  const { key: visitKey } = useLocation();
  const { user } = useAuth();
  const userId = user?.id || null;
  const [mapId, setMapId] = useState(() => (enabled ? startingMap(userId) : null));
  const [confirmed, setConfirmed] = useState(false);
  const [error, setError] = useState(null);
  const [errorReason, setErrorReason] = useState(null);
  const [noMap, setNoMap] = useState(false);
  // A new visit (the site bar's "My map" from a map's own address, or from the passport after
  // switching it) starts from the map last open, unconfirmed, before its first render
  const [visit, setVisit] = useState(visitKey);
  if (visit !== visitKey) {
    setVisit(visitKey);
    if (enabled) {
      setMapId(startingMap(userId));
      setConfirmed(false);
    }
  }

  useEffect(() => {
    if (!enabled) return undefined;
    let cancelled = false;
    myMaps
      .load(userId)
      .then((list) => {
        if (cancelled) return;
        const pick = pickYourMap(list, userId);
        if (pick) {
          setMapId(pick.id);
          rememberDefaultMap(userId, pickDefaultMap(list).id);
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
