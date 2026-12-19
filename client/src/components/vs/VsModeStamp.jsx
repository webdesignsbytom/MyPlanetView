import React from 'react';
// Constants
import { CompanyName } from '@/utils/constants/constants';
// Components
import RoundStamp from '@/components/common/RoundStamp';
// Utils
import { STAMP_CENTRE as C, star } from '@/utils/layout/roundStamp';

/**
 * Vs mode's own stamp (19 Dec 2026, the user's wish: "a bg vs mode stamp like our company stamp
 * on the contact page"): the passport office's round rubber stamp (RoundStamp) with the site's
 * name round the top, "Head to head" round the foot, a medal on its ribbon above the band and
 * "VS mode" knocked out of the band. In `ink`; decoration, the card says the same in words.
 */
function VsModeStamp({ className = '', ink = 'text-atlas-gold' }) {
  return (
    <RoundStamp
      top={CompanyName.toUpperCase()}
      foot='HEAD TO HEAD'
      band='VS MODE'
      ink={ink}
      tilt={10}
      className={className}
      data-vs-stamp=''
      emblem={
        <g fill='currentColor'>
          {/* The ribbon, two strips meeting at the medal's ring */}
          <path d='M103 52H113L125 73H115Z' />
          <path d='M137 52H127L115 73H125Z' />
          {/* The medal: a ring round a star */}
          <circle cx={C} cy='86' r='15' fill='none' stroke='currentColor' strokeWidth='2.4' />
          <circle cx={C} cy='86' r='10.5' fill='none' stroke='currentColor' strokeWidth='1.2' />
          <path d={star(C, 86.8, 8)} />
        </g>
      }
    />
  );
}

export default VsModeStamp;
