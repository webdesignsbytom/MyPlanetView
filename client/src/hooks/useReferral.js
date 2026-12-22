import { useEffect, useMemo, useState } from 'react';
// Api
import { createReferral, getReferral } from '@/api/referralsApi';
// Utils
import { FOR_THE_VISIT, ask, forget, prefetch, recall, remember } from '@/utils/data/panelCache';
import { inviteLinkFor } from '@/utils/plans/promoCodes';

// The member's own invite ("Give a month, get a month", docs/API.md): their code and what it has
// brought, kept for the visit in the panel cache (utils/data/panelCache.js: in memory, cleared on
// signing in or out), so Settings' "A free month from you" and the account page's "Invite a
// friend" show it at once and ask again quietly (21 Dec 2026, the user's wish: the invite link in
// Settings too, never only on the account page).
const KEY = 'referral';
const pick = (reply) => reply.referral;
const LOAD_FAILED = 'Your invite couldn’t be loaded.';
const MAKE_FAILED = 'Your link couldn’t be made. Please try again.';

/** The invite fetched and kept, unless it's here or on its way (the map's loading screen, for its owner). Settles, never rejects. */
export const preloadReferral = () => prefetch(KEY, getReferral, pick);

/** The invite kept for this visit, or null. */
export const keptReferral = () => recall(KEY, FOR_THE_VISIT);

/**
 * The member's invite: `referral` (`{ code, perYear, friendsJoined, … }`, null until it's here),
 * `link` (the sign-up page with their code, null with no code yet), `make()` (their code made
 * now: a verified address), `busy` while it's made, and `error`, what went wrong.
 */
export default function useReferral() {
  const [referral, setReferral] = useState(keptReferral);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    let alive = true;
    ask(KEY, getReferral, pick).then(
      // An answer from before a code was made never takes the code away
      (loaded) => alive && setReferral((now) => (now?.code && !loaded?.code ? now : loaded)),
      // Only said with nothing to show: a quiet check that fails keeps the copy
      () => alive && !keptReferral() && setError(LOAD_FAILED),
    );
    return () => {
      alive = false;
    };
  }, []);

  const link = useMemo(() => (referral?.code ? inviteLinkFor(referral.code, window.location.origin) : null), [referral?.code]);

  const make = async () => {
    setBusy(true);
    setError(null);
    try {
      const { referral: made } = await createReferral();
      // A fetch still on its way from before is dropped, so its answer (no code) isn't kept
      forget(KEY);
      remember(KEY, made);
      setReferral(made);
    } catch (err) {
      setError(err.friendlyMessage || MAKE_FAILED);
    } finally {
      setBusy(false);
    }
  };

  return { referral, link, busy, error, make };
}
