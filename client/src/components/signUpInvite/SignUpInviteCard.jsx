import React, { useEffect, useId } from 'react';
import { Link } from 'react-router-dom';
import { FaGift } from 'react-icons/fa';
import { FiArrowRight } from 'react-icons/fi';
// Components
import CloseStamp from '@/components/common/CloseStamp';
import WorldMapIcon from '@/components/map/WorldMapIcon';
// Utils
import { CAP_CENTRED } from '@/utils/layout/capCentred';
import { markSignUpInviteSeen, signUpInvitePath, signUpInviteWords } from '@/utils/sharing/signUpInvite';

/**
 * "Like Charlie’s map? Make your own": the card that rises from the foot of a shared map or
 * trip once its visitor has looked around (useSignUpInvite says when; docs/API.md "Where
 * sign-ups come from"). Headed as the site's panels are (21 Dec 2026, the user's report: it
 * "needs a style improvement and a close button as just a cross button in the top right"): the
 * title in gold capitals on the lighter strip with the close stamp at its right, the gold rule
 * under it; then the gold world map beside the first line, the owner's free month (when the share
 * reply has their code) on a dashed gold ticket with a gift, and "Make my map", which goes to
 * sign-up with that code (`code`) and the campaign tags. The close stamp ("Not now") closes it
 * for the visit (`onClose`). Showing it counts as its turn for the visit. Not a dialog: it takes no
 * focus and the page behind it carries on.
 */
function SignUpInviteCard({ kind = 'map', from = null, code = null, onClose, className = '' }) {
  const titleId = useId();
  const words = signUpInviteWords({ kind, from, code });
  const [first, offer] = words.lines;

  useEffect(() => {
    markSignUpInviteSeen();
  }, []);

  return (
    <aside
      aria-labelledby={titleId}
      data-signup-invite={code ? 'code' : ''}
      className={`atlas-card pointer-events-auto grid w-full max-w-md overflow-hidden text-colour4 motion-safe:animate-rise-in ${className}`}
    >
      <header className='grid' data-signup-invite-header=''>
        <div className='paper-aged grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 py-3 pr-3 pl-5'>
          {/* Centred on the close stamp by its capitals (21 Dec 2026, the user's report) */}
          <h2
            id={titleId}
            className={`min-w-0 text-xl leading-tight font-bold tracking-wide text-balance text-atlas-title uppercase ${CAP_CENTRED}`}
            data-signup-invite-title=''
          >
            {words.title}
          </h2>
          <CloseStamp label='Not now' onClick={onClose} />
        </div>
        <span aria-hidden='true' className='atlas-rule mx-5 h-px' />
      </header>
      <div className='grid gap-3 px-5 pt-3 pb-5'>
        <div className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-4'>
          <WorldMapIcon className='w-16 text-atlas-gold' />
          <p className='leading-snug'>{first}</p>
        </div>
        {offer ? (
          <p
            className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3 rounded-lg border border-dashed border-atlas-gold-muted px-3 py-2 text-sm leading-snug'
            data-signup-invite-offer=''
          >
            <FaGift aria-hidden='true' className='text-lg text-atlas-gold' />
            <span>{offer}</span>
          </p>
        ) : null}
        <Link to={signUpInvitePath({ kind, code })} className='btn-poster grid-cols-[auto_auto] justify-center gap-2'>
          <span>Make my map</span>
          <FiArrowRight aria-hidden='true' className='self-center' />
        </Link>
      </div>
    </aside>
  );
}

export default SignUpInviteCard;
