import React from 'react';

/**
 * Gold lines either side of a compass star (19 Dec 2026, the user's designs): under the trip
 * planner's title (PlanTripHero) and the welcome's (WelcomeDialog). Decorative. `className` sets its width
 * (it fills its row); anything else given (a data-* mark) goes on it.
 */
function CompassRule({ className = '', ...rest }) {
  return (
    <div
      aria-hidden='true'
      className={`grid w-full grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] items-center gap-2 text-atlas-gold ${className}`}
      {...rest}
    >
      <span className='h-px bg-linear-to-r from-transparent to-atlas-gold' />
      <svg viewBox='-8 -8 16 16' focusable='false' className='size-5'>
        {/* The four diagonal points, smaller and paler, behind the four cardinal ones */}
        <path d='M 4.2 -4.2 L 1 0 L 4.2 4.2 L 0 1 L -4.2 4.2 L -1 0 L -4.2 -4.2 L 0 -1 Z' fill='currentColor' opacity='0.6' />
        <path d='M 0 -8 L 1.6 -1.6 L 8 0 L 1.6 1.6 L 0 8 L -1.6 1.6 L -8 0 L -1.6 -1.6 Z' fill='currentColor' />
      </svg>
      <span className='h-px bg-linear-to-l from-transparent to-atlas-gold' />
    </div>
  );
}

export default CompassRule;
