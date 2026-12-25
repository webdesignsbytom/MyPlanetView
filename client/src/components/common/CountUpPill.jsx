import React, { useEffect } from 'react';
// Components
import RollingCount from '@/components/common/RollingCount';

// How long the pill is on screen: it fades out by then (index.css count-pill)
export const SHOWN_MS = 2600;

/**
 * A count going up after a tick (25 Dec 2026, the user's wish): a small pill, "Capitals 12",
 * whose number rolls up to the new one, then fades away; `onDone` once it has gone. Said once to
 * a screen reader as the label and the new number. `className` places it (the ticket floats it
 * beside its box, taking no room, so the line never grows and shrinks: 26 Dec 2026).
 */
function CountUpPill({ label, from, to, onDone, className = '' }) {
  useEffect(() => {
    const timer = setTimeout(() => onDone?.(), SHOWN_MS);
    return () => clearTimeout(timer);
  }, [onDone]);

  return (
    <span
      role='status'
      className={`${className} inline-grid animate-count-pill grid-flow-col items-baseline gap-1.5 rounded-full border border-atlas-gold-muted px-2 py-0.5`}
      data-count-up={to}
    >
      <span className='text-2xs font-semibold uppercase tracking-wide'>{label}</span>
      <RollingCount from={from} to={to} className='font-atlas text-sm font-bold text-atlas-gold-bright' />
    </span>
  );
}

export default CountUpPill;
