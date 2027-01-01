import React from 'react';
// The passport page's fine lines (.bucket-visa-page)
import '@/styles/bucketList.css';
// Icons
import { FaPlane } from 'react-icons/fa';
// Components
import { AddButton, Way } from './cardParts';
import { cardNumbers, cardWays } from './cardData';

// Each number a rubber stamp, as the passport's: its own shape, its own ink (fixed colours, never
// the inks that change with the device's dark mode, nor the poster reds an atlas page points at
// its gold), its own tilt and place
const STAMPS = {
  items: {
    kicker: 'Entry',
    shape: 'size-36 rounded-full',
    ink: 'border-(--atlas-red-top) text-(--atlas-red-top)',
    lay: '-rotate-6 justify-self-start md:justify-self-center',
  },
  done: {
    kicker: 'Arrived',
    shape: 'w-40 rounded-md px-4 py-3',
    ink: 'border-atlas-night text-atlas-night',
    lay: 'rotate-3 justify-self-center md:mt-8',
  },
  left: {
    kicker: 'Valid any day',
    shape: 'h-32 w-48 rounded-[50%] pt-1',
    ink: 'border-poster-green text-poster-green',
    lay: '-rotate-2 justify-self-end md:justify-self-center',
  },
};
// A way on: a navy outline on the cream, filled navy under the pointer
const OUTLINE =
  'grid grid-flow-col items-center justify-center gap-2.5 rounded-full border-2 border-atlas-deep px-5 py-3 text-base leading-tight text-atlas-deep transition-colors hover:bg-atlas-deep hover:text-atlas-cream';

/**
 * Option 7 of the bucket list page's numbers card (16 Dec 2026, the user's wish: "draw another
 * few designs in the lab"): a passport open at its visa page, navy leather round a cream page
 * with fine security lines (styles/bucketList.css .bucket-visa-page), the three numbers rubber
 * stamps in red, navy and green inks, round, square and oval, each tilted; then "Add an
 * experience" and the ways on as navy outlines. The same props as TicketsCard.
 */
function PassportCard({ progress, yours, ownMap, mapHref, onAdd = null, onShowList }) {
  const { stats, done, items } = cardNumbers(progress, yours);
  return (
    <div data-card-option='passport' data-bucket-stats='' data-bucket-progress={done} className='grid w-full gap-6 justify-self-center lg:w-[calc(100%-4rem)] xl:w-3/4'>
      {/* The passport: its leather round the page */}
      <div className='rounded-2xl bg-linear-to-br from-atlas-raised to-atlas-deep p-3 shadow-[0_10px_24px_var(--atlas-shadow)] sm:p-4'>
        <div className='bucket-visa-page grid gap-5 rounded-lg px-5 py-5 text-atlas-deep sm:px-8 sm:py-6'>
          <p className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 border-b border-atlas-gold-muted/60 pb-3 text-xs font-bold uppercase tracking-xl'>
            <span className='grid grid-flow-col items-center justify-start gap-2'>
              <FaPlane aria-hidden='true' className='size-3.5' /> Visas · Bucket list
            </span>
            <span aria-hidden='true' className='tabular-nums lining-nums'>{String(items).padStart(2, '0')}</span>
          </p>
          <ul aria-label='The list in numbers' className='grid gap-4 py-2 md:grid-cols-3 md:items-start'>
            {stats.map((stat) => {
              const stamp = STAMPS[stat.id];
              return (
                <li key={stat.id} className={`grid ${stamp.lay}`}>
                  <span
                    className={`grid place-content-center justify-items-center gap-1 border-[5px] border-double text-center opacity-90 mix-blend-multiply ${stamp.shape} ${stamp.ink}`}
                  >
                    <span aria-hidden='true' className='text-2xs font-bold uppercase tracking-xl'>
                      {stamp.kicker}
                    </span>
                    <span className='grid justify-items-center gap-1' data-bucket-stat={stat.id}>
                      <strong className='text-4xl font-bold leading-none tabular-nums lining-nums'>{stat.count}</strong>{' '}
                      <span className='text-xs font-bold uppercase leading-tight tracking-wider'>
                        <span className='block'>{stat.lines[0]}</span> <span className='block'>{stat.lines[1]}</span>
                      </span>
                    </span>
                  </span>
                </li>
              );
            })}
          </ul>
        </div>
      </div>
      <div className='grid gap-3 sm:grid-cols-2 lg:grid-cols-[1.3fr_1fr_1fr_1fr]'>
        <AddButton onAdd={onAdd} />
        {cardWays({ ownMap, yours, mapHref, onShowList }).map((way) => (
          <Way key={way.key} way={way} className={OUTLINE}>
            <way.Icon className='h-6 w-auto shrink-0' />
            {way.label}
          </Way>
        ))}
      </div>
    </div>
  );
}

export default PassportCard;
