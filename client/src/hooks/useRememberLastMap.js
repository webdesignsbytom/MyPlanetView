import { useEffect } from 'react';
// Auth
import { useAuth } from '@/auth/AuthContext';
// Utils
import { rememberLastMap } from '@/utils/map/lastMap';

/**
 * Notes `mapId` (null while nothing is open) as the map the signed-in user last had open, so
 * every page with no map in its address opens it (utils/map/lastMap.js, hooks/useDefaultMap.js
 * pickYourMap; 16 Dec 2026, the user's wish: "Once a map is selected we need to make sure its
 * the one used site wide"). Only once it has opened, never through a share link.
 */
export default function useRememberLastMap(mapId) {
  const { user } = useAuth();
  const userId = user?.id || null;
  useEffect(() => {
    if (mapId) rememberLastMap(userId, mapId);
  }, [userId, mapId]);
}
