import React, { useState } from 'react';
import { Link } from 'react-router-dom';
// Components
import LuggageTag from '@/components/map/LuggageTag';
import CloseStamp from '@/components/common/CloseStamp';
// Utils
import { MAKE_YOUR_OWN, signUpInvitePath } from '@/utils/sharing/signUpInvite';

export const MAKE_YOUR_OWN_CLOSED_KEY = 'mpv:makeYourOwnClosed';

function closedThisVisit() {
  try {
    return sessionStorage.getItem(MAKE_YOUR_OWN_CLOSED_KEY) === '1';
  } catch {
    // Storage blocked: the tag shows
    return false;
  }
}

/**
 * "Make your own travel map, free": a small tag on a shared map and a shared trip for someone
 * signed out (docs/API.md "Where sign-ups come from"; 10 Dec 2026, job 3), to sign-up with the
 * campaign tags (`utm_source=shared`, `utm_medium` the kind) and the owner's invite code when
 * the share reply has one. `closable` (the shared map's, at the top in the middle; 21 Dec 2026,
 * the user's report: it couldn't be closed) gives it a close stamp; closed, it stays away for the
 * visit (sessionStorage). The share pages are browser-only, so storage may be read in a render.
 */
function MakeYourOwnTag({ kind = 'map', code = null, closable = false, className = '' }) {
  const [closed, setClosed] = useState(() => closable && closedThisVisit());
  const to = signUpInvitePath({ kind, code });

  if (!closable) {
    return (
      <LuggageTag as={Link} to={to} data-make-your-own={kind} className={`font-medium underline-offset-2 hover:underline ${className}`}>
        {MAKE_YOUR_OWN}
      </LuggageTag>
    );
  }
  if (closed) return null;

  const close = () => {
    try {
      sessionStorage.setItem(MAKE_YOUR_OWN_CLOSED_KEY, '1');
    } catch {
      // Storage blocked: it closes for now
    }
    setClosed(true);
  };

  return (
    <LuggageTag className={`grid-cols-[minmax(0,1fr)_auto] gap-2 ${className}`} data-make-your-own-tag={kind}>
      <Link to={to} data-make-your-own={kind} className='py-0.5 font-medium text-balance underline-offset-2 hover:underline'>
        {MAKE_YOUR_OWN}
      </Link>
      <CloseStamp small onClick={close} label={`Close: ${MAKE_YOUR_OWN}`} />
    </LuggageTag>
  );
}

export default MakeYourOwnTag;
