import { useCallback, useEffect, useRef } from 'react';

// How long a lock waits, once it's no longer wanted, for the Escape press still held down to be
// let go (a key's release comes well within this; a lost one mustn't keep the key for good)
const RELEASE_WAIT_MS = 1500;

// The components keeping the key now: the browser has one lock for the page, so it's let go only
// when the last of them has done with it (a show closed and another opened straight after)
let holders = 0;

const keyboardApi = () => (typeof navigator === 'undefined' ? null : navigator.keyboard || null);

/**
 * Keeps the Escape key for the page while `active` (2 Jan 2027, the browser test run's finding 29;
 * the user: "closing the slideshow full screen should not exit the apps full screen mode"). In a
 * page that's full screen, Escape is the browser's: it leaves full screen, and a page can't stop it,
 * save with the Keyboard Lock API (Chrome, Edge and Opera on a computer). With Escape locked, a
 * short press reaches the page instead, and holding it down for two seconds still leaves full
 * screen, as the browser's own note says. The lock works only in full screen, so it's asked for only
 * while the page is. Where the browser has no lock (Firefox, Safari, phones) or refuses it (an
 * embedded page), nothing changes, and Escape leaves full screen as ever.
 *
 * -> `{ kept, held }`: `kept()` whether a short Escape press reaches the page now (locked, the
 * page full screen); `held()` whether the last Escape press is the key held down (a repeat).
 * When no longer wanted, the lock is let go once the Escape press that ended it is released, so
 * that release is never the browser's to leave full screen with.
 */
export default function useEscapeKeyLock(active) {
  const lockedRef = useRef(false);
  const repeatRef = useRef(false);
  const downRef = useRef(false);

  // Whether Escape is down, and held (a repeat). On the window, in the capture phase, so it's
  // known before any dialog's own Escape handler (those listen on the document) asks
  useEffect(() => {
    const onKeyDown = (e) => {
      if (e.key !== 'Escape') return;
      downRef.current = true;
      repeatRef.current = Boolean(e.repeat);
    };
    const onKeyUp = (e) => {
      if (e.key !== 'Escape') return;
      downRef.current = false;
      repeatRef.current = false;
    };
    window.addEventListener('keydown', onKeyDown, true);
    window.addEventListener('keyup', onKeyUp, true);
    return () => {
      window.removeEventListener('keydown', onKeyDown, true);
      window.removeEventListener('keyup', onKeyUp, true);
    };
  }, []);

  useEffect(() => {
    const keyboard = keyboardApi();
    if (!active || typeof keyboard?.lock !== 'function') return undefined;
    let gone = false;
    holders += 1;
    try {
      Promise.resolve(keyboard.lock(['Escape'])).then(
        () => {
          if (!gone) lockedRef.current = true;
        },
        () => {},
      );
    } catch {
      // Refused: Escape stays the browser's
    }

    return () => {
      gone = true;
      lockedRef.current = false;
      const release = () => {
        holders = Math.max(0, holders - 1);
        if (!holders) keyboard.unlock?.();
      };
      if (!downRef.current) {
        release();
        return;
      }
      // The press that ended it is still down: let go once it's released
      let timer = null;
      const onKeyUp = (e) => {
        if (e.key !== 'Escape') return;
        window.removeEventListener('keyup', onKeyUp, true);
        window.clearTimeout(timer);
        release();
      };
      timer = window.setTimeout(() => {
        window.removeEventListener('keyup', onKeyUp, true);
        release();
      }, RELEASE_WAIT_MS);
      window.addEventListener('keyup', onKeyUp, true);
    };
  }, [active]);

  const kept = useCallback(() => lockedRef.current && typeof document !== 'undefined' && Boolean(document.fullscreenElement), []);
  const held = useCallback(() => repeatRef.current, []);
  return { kept, held };
}
