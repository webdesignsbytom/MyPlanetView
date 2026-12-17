import { useEffect, useState } from 'react';

// Life's One Shots' photo credits (utils/oneShots/oneShotPhotos.js, generated) are their own
// chunk, fetched the first time they're wanted and kept for the session, as the landmarks'
// (hooks/useLandmarkPhotos.js). Until they arrive the items show without photos.
let loaded = null;
let pending = null;

export function preloadOneShotPhotos() {
  pending ||= import('@/utils/oneShots/oneShotPhotos').then(
    (module) => (loaded = module),
    (err) => {
      pending = null;
      throw err;
    },
  );
  return pending;
}

// The credits once here (null until then), and whether fetching them failed
function useCredits(enabled) {
  const [state, setState] = useState(() => ({ data: loaded, failed: false }));
  useEffect(() => {
    if (!enabled) return undefined;
    if (loaded) {
      setState({ data: loaded, failed: false });
      return undefined;
    }
    let live = true;
    preloadOneShotPhotos().then(
      (module) => live && setState({ data: module, failed: false }),
      () => live && setState({ data: null, failed: true }),
    );
    return () => {
      live = false;
    };
  }, [enabled]);
  return state;
}

export default function useOneShotPhotos({ enabled = true } = {}) {
  const { data } = useCredits(enabled);
  return enabled ? data : null;
}

/**
 * The credits with whether they're still on their way (`{ photos, loading }`), for Life's One
 * Shots' panel, which shows its loading page until they're here (17 Dec 2026, the user's wish). A
 * chunk that couldn't be fetched isn't loading: the items show without photos, as before.
 */
export function useOneShotPhotoState({ enabled = true } = {}) {
  const { data, failed } = useCredits(enabled);
  return { photos: enabled ? data : null, loading: enabled && !data && !failed };
}
