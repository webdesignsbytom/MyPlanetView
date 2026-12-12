import React from 'react';
import { Link } from 'react-router-dom';
// Components
import LuggageTag from '@/components/map/LuggageTag';
// Utils
import { MAKE_YOUR_OWN, signUpInvitePath } from '@/utils/sharing/signUpInvite';

/**
 * "Make your own travel map, free": a small tag on a shared map and a shared trip for someone
 * signed out (docs/API.md "Where sign-ups come from"; 10 Dec 2026, job 3), to sign-up with the
 * campaign tags (`utm_source=shared`, `utm_medium` the kind) and the owner's invite code when
 * the share reply has one.
 */
function MakeYourOwnTag({ kind = 'map', code = null, className = '' }) {
  return (
    <LuggageTag as={Link} to={signUpInvitePath({ kind, code })} data-make-your-own={kind} className={`font-medium underline-offset-2 hover:underline ${className}`}>
      {MAKE_YOUR_OWN}
    </LuggageTag>
  );
}

export default MakeYourOwnTag;
