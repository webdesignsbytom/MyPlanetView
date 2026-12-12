import React, { useEffect, useId } from 'react';
import { Link } from 'react-router-dom';
// Utils
import { markSignUpInviteSeen, signUpInvitePath, signUpInviteWords } from '@/utils/sharing/signUpInvite';

/**
 * "Like Charlie’s map? Make your own": the card that rises from the foot of a shared map or
 * trip once its visitor has looked around (useSignUpInvite says when; docs/API.md "Where
 * sign-ups come from"). "Make my map" goes to sign-up with the owner's invite code (`code`,
 * when the share reply has one) and the campaign tags; "Not now" closes it for the visit
 * (`onClose`). Showing it counts as its turn for the visit. Not a dialog: it takes no focus
 * and the page behind it carries on.
 */
function SignUpInviteCard({ kind = 'map', from = null, code = null, onClose, className = '' }) {
  const titleId = useId();
  const words = signUpInviteWords({ kind, from, code });

  useEffect(() => {
    markSignUpInviteSeen();
  }, []);

  return (
    <aside
      aria-labelledby={titleId}
      data-signup-invite={code ? 'code' : ''}
      className={`atlas-card pointer-events-auto grid w-full max-w-md gap-3 px-5 py-4 text-colour4 motion-safe:animate-rise-in ${className}`}
    >
      <h2 id={titleId} className='font-atlas text-xl font-bold'>
        {words.title}
      </h2>
      {words.lines.map((line) => (
        <p key={line} className='leading-relaxed'>
          {line}
        </p>
      ))}
      <div className='grid gap-2 xs:grid-cols-2'>
        <Link to={signUpInvitePath({ kind, code })} className='btn-poster'>
          Make my map
        </Link>
        <button type='button' className='btn-paper' onClick={onClose}>
          Not now
        </button>
      </div>
    </aside>
  );
}

export default SignUpInviteCard;
