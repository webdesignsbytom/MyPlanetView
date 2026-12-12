import { useEffect, useMemo, useState } from 'react';
// API
import { getCapitalSuggestions } from '@/api/travelApi';
// Utils
import { prefetch, recall } from '@/utils/data/panelCache';

const keyFor = (mapId) => `capitalSuggestions:${mapId}`;

/**
 * The capitals a map's photos say it's been to and hasn't ticked (docs/API.md "Capital cities"):
 * an editor's, loaded as the checklist opens and kept for the visit (utils/data/panelCache.js),
 * the ones ticked since left out here. `mapId` null asks nothing. -> `{ suggestions, loading }`
 */
export default function useCapitalSuggestions(mapId, tickedKeys = []) {
  const [reply, setReply] = useState(() => (mapId ? recall(keyFor(mapId)) : null));
  const [loading, setLoading] = useState(() => Boolean(mapId) && !reply);

  useEffect(() => {
    if (!mapId) return undefined;
    let live = true;
    prefetch(keyFor(mapId), () => getCapitalSuggestions(mapId)).then(() => {
      if (!live) return;
      setReply(recall(keyFor(mapId)));
      setLoading(false);
    });
    return () => {
      live = false;
    };
  }, [mapId]);

  const suggestions = useMemo(() => {
    const ticked = new Set(tickedKeys);
    return (reply?.suggestions || []).filter((s) => !ticked.has(s.key));
  }, [reply, tickedKeys]);
  return { suggestions, loading };
}
