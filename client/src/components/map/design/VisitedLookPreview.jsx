import React from 'react';
// Components
import { StarBadgeIcon } from '@/components/map/StarBadge';
// Utils
import { countryOutline } from '@/utils/map/countryOutline';

// France as the map draws it, its main land (countryOutline), worked out once
const FRANCE = countryOutline('FR', { pad: 0.06 });

/**
 * A place been to as each choice of Settings' "Places you’ve been" shows it (18 Dec 2026, the
 * user's design: France on each card): its badge on the land (`look` BADGE), the place in the
 * map's visited colour or metal (`colour`, a CSS colour; COLOUR), or both (BOTH). The badge is the
 * map's own star sticker, so the card shows what the map does.
 */
function VisitedLookPreview({ look, colour }) {
  const coloured = look !== 'BADGE';
  return (
    <span aria-hidden='true' className='relative grid h-16 w-20 place-items-center sm:h-20 sm:w-24' data-visited-preview={look}>
      <svg viewBox={FRANCE.viewBox} className='h-full w-full'>
        {FRANCE.paths.map((d) => (
          <path key={d} d={d} style={{ fill: coloured ? colour : 'var(--atlas-cream)' }} />
        ))}
      </svg>
      {look === 'COLOUR' ? null : <StarBadgeIcon className='absolute h-7 w-7 sm:h-9 sm:w-9' />}
    </span>
  );
}

export default VisitedLookPreview;
