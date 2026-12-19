import React from 'react';
// Constants
import { CompanyName } from '@/utils/constants/constants';
// Components
import RoundStamp from '@/components/common/RoundStamp';
// Utils
import { STAMP_CENTRE as C } from '@/utils/layout/roundStamp';

/**
 * The About page's privacy stamp (20 Dec 2026, the user's wish: "a new private stamp like the last
 * one", the passport office's beside the story): the same round rubber stamp (RoundStamp), the
 * site's name round the top and "Until you share" round the foot, a padlock where the office's
 * globe is, and "Private" knocked out of the band. Its ink `ink`. Decoration: the section says the
 * same in words.
 */
function PrivateStamp({ className = '', ink = 'text-ground-gold' }) {
  return (
    <RoundStamp
      top={CompanyName.toUpperCase()}
      foot='UNTIL YOU SHARE'
      band='PRIVATE'
      ink={ink}
      tilt={7}
      className={className}
      data-private-stamp=''
      emblem={
        // A padlock above the band, drawn in the globe's lines: its shackle and body, and a keyhole
        <g>
          <g fill='none' stroke='currentColor' strokeWidth='2.2' strokeLinejoin='round'>
            <path d={`M${C - 11} 75V67a11 11 0 0 1 22 0v8`} />
            <rect x={C - 19} y='75' width='38' height='23' rx='3' />
          </g>
          <g fill='currentColor'>
            <circle cx={C} cy='84' r='3.2' />
            <path d={`M${C - 1.6} 85.5h3.2l1 6.5h-5.2z`} />
          </g>
        </g>
      }
    />
  );
}

export default PrivateStamp;
