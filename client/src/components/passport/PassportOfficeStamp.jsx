import React from 'react';
// Constants
import { CompanyName } from '@/utils/constants/constants';
// Components
import RoundStamp from '@/components/common/RoundStamp';
// Utils
import { STAMP_CENTRE as C } from '@/utils/layout/roundStamp';

/**
 * The passport office's own stamp, on the back page under "How stamps work" (16 Dec 2026, the
 * user's wish: "a special My Planet View stamp"): a round rubber stamp (RoundStamp), the site's
 * name round the top and "Passport office" round the foot, a globe, "Official" knocked out of a
 * band of ink across the middle, and stars. Always the same tilt, unlike the places' stamps; its
 * ink the passport's blue, or `ink` (the contact page's gold, in the room under its "Get in
 * touch" card, 16 Dec 2026, the user's wish). Decoration: the page says the same in words.
 */
function PassportOfficeStamp({ className = '', ink = 'text-colour7' }) {
  return (
    <RoundStamp
      top={CompanyName.toUpperCase()}
      foot='PASSPORT OFFICE'
      band='OFFICIAL'
      ink={ink}
      className={className}
      data-passport-office-stamp=''
      emblem={
        // The globe above the band: its rim, the equator, two parallels and the meridians
        <g fill='none' stroke='currentColor' strokeWidth='1.6'>
          <circle cx={C} cy='78' r='19' strokeWidth='2.2' />
          <path d='M101 78H139M104 68H136M104 88H136M120 59V97' />
          <ellipse cx={C} cy='78' rx='7.5' ry='19' />
          <ellipse cx={C} cy='78' rx='14' ry='19' />
        </g>
      }
    />
  );
}

export default PassportOfficeStamp;
