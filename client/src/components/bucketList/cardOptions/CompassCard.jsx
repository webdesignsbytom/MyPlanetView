import React from 'react';
// Components
import { AddButton, GOLD_BUTTON, Way } from './cardParts';
import { STAT_ICONS, cardNumbers, cardWays } from './cardData';

// A way on as a slim gold-edged pill
const PILL =
  'grid grid-flow-col items-center justify-center gap-2 whitespace-nowrap rounded-full border border-atlas-gold-muted px-4 py-2.5 text-base leading-tight text-atlas-cream transition-colors hover:border-atlas-gold hover:bg-atlas-gold/10 hover:text-atlas-gold-bright';
// The dial's ring: its length, for the gold arc's dashes
const RING = 2 * Math.PI * 70;
// Its ticks round the edge, one every 15°, the four points longer
const TICKS = Array.from({ length: 24 }, (_, i) => i * 15);

/**
 * Option 3 of the bucket list page's numbers card (16 Dec 2026, to pick from): a compass dial on
 * the left, its gold arc as far round as the list is ticked off and the share in its middle; the
 * three numbers beside it, each after its line icon; then "Add an experience" and the ways on as
 * slim pills. The same props as BucketJourney.
 */
function CompassCard({ progress, yours, ownMap, mapHref, onAdd = null, onShowList }) {
  const { stats, items, done, share, percent } = cardNumbers(progress, yours);
  return (
    <div data-card-option='compass' className='atlas-card grid w-full items-center gap-8 justify-self-center px-6 py-7 text-atlas-cream sm:px-10 lg:w-[calc(100%-4rem)] xl:w-3/4 lg:grid-cols-[auto_minmax(0,1fr)] lg:gap-12'>
      <div
        role='progressbar'
        aria-label='Ticked off'
        aria-valuemin={0}
        aria-valuemax={items}
        aria-valuenow={done}
        aria-valuetext={`${done} of ${items} ticked off`}
        className='relative grid size-48 place-items-center justify-self-center'
      >
        <svg viewBox='0 0 180 180' aria-hidden='true' focusable='false' className='absolute inset-0 size-full text-atlas-gold'>
          <circle cx='90' cy='90' r='86' fill='none' stroke='currentColor' strokeWidth='1' opacity='0.5' />
          {TICKS.map((angle) => (
            <line
              key={angle}
              x1='90'
              y1={angle % 90 ? 7 : 4}
              x2='90'
              y2={angle % 90 ? 12 : 15}
              stroke='currentColor'
              strokeWidth={angle % 90 ? 1 : 2}
              transform={`rotate(${angle} 90 90)`}
            />
          ))}
          <circle cx='90' cy='90' r='70' fill='none' stroke='currentColor' strokeWidth='9' opacity='0.18' />
          <circle
            cx='90'
            cy='90'
            r='70'
            fill='none'
            stroke='currentColor'
            strokeWidth='9'
            strokeLinecap='round'
            strokeDasharray={`${share * RING} ${RING}`}
            transform='rotate(-90 90 90)'
          />
        </svg>
        <span aria-hidden='true' className='relative grid justify-items-center gap-1'>
          <span className='text-5xl font-bold leading-none tabular-nums lining-nums text-atlas-gold'>{percent}%</span>
          <span className='text-sm uppercase tracking-xl text-atlas-muted'>Ticked off</span>
        </span>
      </div>

      <div className='grid gap-6'>
        <ul aria-label='The list in numbers' className='grid gap-4 sm:grid-cols-3 sm:gap-0'>
          {stats.map((stat, index) => {
            const Icon = STAT_ICONS[stat.id];
            return (
              <li
                key={stat.id}
                className={`grid grid-cols-[3rem_minmax(0,1fr)] items-center gap-x-3 sm:grid-cols-1 sm:justify-items-center sm:gap-y-2 sm:px-3 sm:text-center ${
                  index ? 'sm:border-l sm:border-atlas-gold/40' : ''
                }`}
              >
                <Icon className='row-span-2 h-10 w-auto justify-self-center text-atlas-gold sm:row-span-1' />
                <strong className='text-4xl font-semibold leading-none tabular-nums lining-nums text-atlas-gold'>{stat.count}</strong>{' '}
                <span className='text-base leading-snug'>{stat.lines.join(' ')}</span>
              </li>
            );
          })}
        </ul>
        <span aria-hidden='true' className='h-px bg-atlas-gold/40' />
        {/* The gold button a row of its own, the three ways on side by side under it */}
        <div className='grid gap-3 sm:grid-cols-3'>
          <AddButton onAdd={onAdd} className={`${GOLD_BUTTON} sm:col-span-3`} />
          {cardWays({ ownMap, yours, mapHref, onShowList }).map((way) => (
            <Way key={way.key} way={way} className={PILL}>
              <way.Icon className='h-5 w-auto shrink-0 text-atlas-gold' />
              {way.label}
            </Way>
          ))}
        </div>
      </div>
    </div>
  );
}

export default CompassCard;
