import React from 'react';

/**
 * The gold line between the travel statistics' rows (18 Dec 2026, the user's design), fading in
 * from either side to a small four-pointed star in its middle. Decorative.
 */
function StatsRule() {
  return (
    <div aria-hidden='true' className='grid grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] items-center gap-2 text-atlas-gold' data-stats-rule=''>
      <span className='h-px bg-linear-to-r from-atlas-gold-muted/10 to-atlas-gold-muted' />
      <svg viewBox='-6 -6 12 12' focusable='false' className='size-3'>
        <path d='M 0 -6 L 1.3 -1.3 L 6 0 L 1.3 1.3 L 0 6 L -1.3 1.3 L -6 0 L -1.3 -1.3 Z' fill='currentColor' />
      </svg>
      <span className='h-px bg-linear-to-l from-atlas-gold-muted/10 to-atlas-gold-muted' />
    </div>
  );
}

export default StatsRule;
