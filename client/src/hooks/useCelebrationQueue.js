import { useCallback, useRef, useState } from 'react';
// Components
import { CelebrationDialog } from '@/components/map/lazyMapPanels';
// Hooks
import { preloadLandmarks } from '@/hooks/useLandmarks';
// Utils
import { celebrationOutlineCode } from '@/utils/map/celebrations';
import { preloadOutlineDetail } from '@/utils/map/countryOutline';

// The longest a celebration waits for a small place's detailed outline, as the map page's
const OUTLINE_WAIT_MS = 1000;
const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

/**
 * Celebrations shown one after another off the map page (the photo scan: each country it adds,
 * 22 Dec 2026, the user's wish), as MapExperience queues its own: each opens once its dialog's
 * code, the landmarks and a small place's detailed outline are in (the outline waited for up to
 * a second), so it opens at its size. None while `wanted` is false (the map setting
 * `showCelebrations`). -> `{ current, id, waiting, celebrate(items), close, skipRest }`:
 * `current` the one showing (CelebrationDialog's `celebration`), `id` its own number for its
 * `key`, `waiting` how many are behind it.
 */
export default function useCelebrationQueue({ wanted = true } = {}) {
  const [queue, setQueue] = useState([]);
  const count = useRef(0);
  const celebrate = useCallback(
    (items) => {
      if (!wanted || !items?.length) return;
      const outlines = Promise.all(items.map(celebrationOutlineCode).filter(Boolean).map(preloadOutlineDetail));
      Promise.all([CelebrationDialog.preload(), preloadLandmarks(), Promise.race([outlines, wait(OUTLINE_WAIT_MS)])]).then(
        () => setQueue((was) => [...was, ...items.map((value) => ({ id: (count.current += 1), value }))]),
        () => {},
      );
    },
    [wanted],
  );
  const close = useCallback(() => setQueue((was) => was.slice(1)), []);
  const skipRest = useCallback(() => setQueue([]), []);
  return { current: queue[0]?.value ?? null, id: queue[0]?.id ?? null, waiting: Math.max(0, queue.length - 1), celebrate, close, skipRest };
}
