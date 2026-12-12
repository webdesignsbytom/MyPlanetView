import { useCallback, useEffect, useRef, useState } from 'react';
// Utils
import { INVITE_AFTER_COUNTRIES, INVITE_AFTER_MS, markSignUpInviteSeen, signUpInviteSeen } from '@/utils/sharing/signUpInvite';

/**
 * When the "Make your own map" card is due on a shared map or trip (utils/sharing/signUpInvite.js):
 * `enabled` for someone signed out on a share link, `ready` once the page is drawn (the minute
 * counts from then). The page calls `countryOpened(code)` as countries open and
 * `slideshowEnded()` at a show's end card. -> `{ due, countryOpened, slideshowEnded, close }`:
 * `due` stays true until "Not now" (`close`), and it's never due again in a visit once it
 * has shown (the card notes that as it shows). The page keeps it away while a panel, the
 * photo viewer or a slideshow is open.
 */
export default function useSignUpInvite({ enabled, ready = true }) {
  const [due, setDue] = useState(false);
  const [done, setDone] = useState(false);
  const countries = useRef(new Set());

  // Read after the first render (storage), so a page drawn on the server matches
  useEffect(() => {
    if (enabled && signUpInviteSeen()) setDone(true);
  }, [enabled]);

  useEffect(() => {
    if (!enabled || !ready || due) return undefined;
    const timer = setTimeout(() => setDue(true), INVITE_AFTER_MS);
    return () => clearTimeout(timer);
  }, [enabled, ready, due]);

  const countryOpened = useCallback(
    (code) => {
      if (!enabled || !code) return;
      countries.current.add(code);
      if (countries.current.size >= INVITE_AFTER_COUNTRIES) setDue(true);
    },
    [enabled],
  );
  const slideshowEnded = useCallback(() => {
    if (enabled) setDue(true);
  }, [enabled]);
  const close = useCallback(() => {
    markSignUpInviteSeen();
    setDone(true);
  }, []);

  return { due: Boolean(enabled && due && !done), countryOpened, slideshowEnded, close };
}
