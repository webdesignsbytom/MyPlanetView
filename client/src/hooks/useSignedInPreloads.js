import { useEffect } from 'react';
// Auth
import { useAuth } from '@/auth/AuthContext';

// How long the browser may put it off for, at most
const IDLE_TIMEOUT_MS = 4000;

const whenIdle = (work) =>
  typeof window.requestIdleCallback === 'function' ? window.requestIdleCallback(work, { timeout: IDLE_TIMEOUT_MS }) : window.setTimeout(work, 1);
const cancelIdle = (id) => (typeof window.cancelIdleCallback === 'function' ? window.cancelIdleCallback(id) : window.clearTimeout(id));

/**
 * Once someone is signed in, the challenges they're in and their own map's bucket list are
 * fetched in the background, when the browser is next idle, and kept for the visit
 * (utils/data/signedInPreloads.js; 14 Dec 2026, the user's wish: those pages open with them,
 * no loading spinner, and only check for changes quietly). Again for each account signed in.
 * The work is loaded only then, so App (on every page's first download) carries none of the
 * API code. `enabled` false (a map framed on another site) fetches nothing.
 */
export default function useSignedInPreloads(enabled = true) {
  const { user } = useAuth();
  const userId = user?.id || null;

  useEffect(() => {
    if (!enabled || !userId) return undefined;
    let wanted = true;
    const id = whenIdle(() => {
      if (!wanted) return;
      import('@/utils/data/signedInPreloads')
        .then(({ preloadSignedIn }) => preloadSignedIn(userId, () => wanted))
        .catch(() => {});
    });
    return () => {
      wanted = false;
      cancelIdle(id);
    };
  }, [enabled, userId]);
}
