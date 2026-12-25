import React from 'react';
// Icons
import { FaPlane } from 'react-icons/fa';
// Components
import { AddButton, Way } from './cardParts';
import { cardNumbers, cardWays } from './cardData';

// A dial's scale: three quarters of a turn, from the bottom left round to the bottom right
const START = 135;
const SWEEP = 270;
const TICKS = 11;
// A way on: a raised navy button, gold-edged, as the departures board's gates
const GATE =
  'grid grid-flow-col items-center justify-center gap-2.5 rounded-[0.7rem] border border-atlas-gold-muted bg-linear-to-b from-atlas-field to-atlas-raised px-4 py-3 text-base leading-tight text-atlas-cream shadow-[0_3px_8px_var(--atlas-shadow)] transition-colors hover:border-atlas-gold hover:text-atlas-gold-bright';

// A point on the dial, `angle` degrees clockwise from the right, `radius` from its middle
const pointAt = (angle, radius) => {
  const rad = (angle * Math.PI) / 180;
  return [60 + radius * Math.cos(rad), 60 + radius * Math.sin(rad)];
};
const xy = ([x, y]) => `${x.toFixed(2)} ${y.toFixed(2)}`;
const arc = (from, to, radius) => `M ${xy(pointAt(from, radius))} A ${radius} ${radius} 0 ${to - from > 180 ? 1 : 0} 1 ${xy(pointAt(to, radius))}`;

/** One instrument: its scale, how far round it is in gold and its needle there. Drawn only: its number is said beside it. */
function Dial({ share }) {
  const end = START + SWEEP * share;
  // Short enough to stay clear of the number below the hub, whichever way it points
  const needle = pointAt(end, 30);
  return (
    <svg viewBox='0 0 120 120' aria-hidden='true' focusable='false' fill='none' strokeLinecap='round' className='block h-auto w-full'>
      <circle cx='60' cy='60' r='57' strokeWidth='1.5' className='fill-atlas-deep stroke-atlas-gold-muted' />
      <circle cx='60' cy='60' r='52' strokeWidth='0.75' className='stroke-atlas-gold-muted/40' />
      {Array.from({ length: TICKS }, (_, i) => {
        const angle = START + (SWEEP / (TICKS - 1)) * i;
        const [x1, y1] = pointAt(angle, 44);
        const [x2, y2] = pointAt(angle, i % 5 === 0 ? 50 : 48);
        return <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} strokeWidth={i % 5 === 0 ? 2 : 1.2} className='stroke-atlas-gold-muted' />;
      })}
      <path d={arc(START, START + SWEEP, 39)} strokeWidth='5' className='stroke-atlas-raised' />
      {share > 0 ? <path d={arc(START, end, 39)} strokeWidth='5' className='stroke-atlas-gold' /> : null}
      <line x1='60' y1='60' x2={needle[0]} y2={needle[1]} strokeWidth='2.5' className='stroke-atlas-gold-bright' />
      <circle cx='60' cy='60' r='5' className='fill-atlas-gold' />
    </svg>
  );
}

/**
 * Option 13 of the bucket list page's numbers card (16 Dec 2026, the user's wish: "i like the
 * first 4 best. can we make some more in that sort of style"): a cockpit's instrument panel, the
 * three numbers each on a dial whose needle and gold arc show its share of the list (the whole
 * list, what's done, what's left); then "Add an experience" and the ways on as gates. The same
 * props as TicketsCard.
 */
function InstrumentsCard({ progress, yours, ownMap, mapHref, onAdd = null, onShowList }) {
  const { stats, items, done, share } = cardNumbers(progress, yours);
  const shares = { items: items ? 1 : 0, done: share, left: items ? 1 - share : 0 };
  return (
    <div data-card-option='instruments' data-bucket-stats='' data-bucket-progress={done} className='atlas-card grid w-full gap-6 justify-self-center px-5 py-6 text-atlas-cream sm:px-8 lg:w-[calc(100%-4rem)] xl:w-3/4'>
      <p className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3 text-2xs font-bold uppercase tracking-xl text-atlas-gold sm:text-xs'>
        <FaPlane aria-hidden='true' className='size-4' />
        Instruments · Bucket list
      </p>
      <ul aria-label='The list in numbers' className='grid grid-cols-3 gap-3 sm:gap-8'>
        {stats.map((stat) => (
          <li key={stat.id} className='grid justify-items-center'>
            <span className='grid w-full max-w-44 justify-items-center gap-2 text-center' data-bucket-stat={stat.id}>
              <span className='relative grid w-full'>
                <Dial share={shares[stat.id]} />
                <strong className='absolute inset-x-0 bottom-[8%] text-2xl font-bold leading-none tabular-nums lining-nums text-atlas-title sm:text-4xl'>{stat.count}</strong>
              </span>{' '}
              <span className='text-xs uppercase leading-snug tracking-wider sm:text-sm'>{stat.lines.join(' ')}</span>
            </span>
          </li>
        ))}
      </ul>
      <div className='grid gap-3 sm:grid-cols-2 lg:grid-cols-[1.3fr_1fr_1fr_1fr]'>
        <AddButton onAdd={onAdd} />
        {cardWays({ ownMap, yours, mapHref, onShowList }).map((way) => (
          <Way key={way.key} way={way} className={GATE}>
            <way.Icon className='h-6 w-auto shrink-0 text-atlas-gold' />
            {way.label}
          </Way>
        ))}
      </div>
    </div>
  );
}

export default InstrumentsCard;
