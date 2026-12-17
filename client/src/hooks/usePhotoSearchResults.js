import { useEffect, useState } from 'react';
// Api
import { searchPhotos } from '@/api/travelApi';
// Utils
import { SEARCH_DELAY_MS } from '@/utils/photos/photoSearch';

const NOTHING = { text: '', results: [], loading: false, error: null };

/**
 * What the photo album's search finds (docs/API.md "Photo tags and search"), asked for a moment
 * after the last key (SEARCH_DELAY_MS), the newest answer kept: `{ text, results, loading, error }`
 * for `text` on a map (`mapId`) or through its link (`shareCode`).
 */
export default function usePhotoSearchResults({ mapId = null, shareCode = null }, text) {
  const [state, setState] = useState(NOTHING);
  const words = text.trim();
  useEffect(() => {
    if (!words) return undefined;
    let current = true;
    setState((prev) => ({ ...prev, loading: true, error: null }));
    const timer = window.setTimeout(() => {
      searchPhotos({ mapId, shareCode }, words).then(
        (reply) => current && setState({ text: words, results: reply.results || [], loading: false, error: null }),
        (err) => current && setState({ text: words, results: [], loading: false, error: err.friendlyMessage || 'The search didn’t work. Please try again.' }),
      );
    }, SEARCH_DELAY_MS);
    return () => {
      current = false;
      window.clearTimeout(timer);
    };
  }, [mapId, shareCode, words]);
  return words ? state : NOTHING;
}
