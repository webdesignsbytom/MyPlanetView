import React from 'react';
// Icons
import { FaPlane } from 'react-icons/fa';
// Components
import { AddButton, Way } from './cardParts';
import PlaneArrow from '@/components/common/PlaneArrow';
import { cardNumbers, cardWays } from './cardData';

// "Add an experience" on the stub: the gold button, a little smaller to fit it
const STUB_ADD =
  'grid grid-flow-col items-center justify-center gap-2.5 whitespace-nowrap rounded-[0.7rem] bg-linear-to-b from-atlas-gold-bright to-atlas-gold px-4 py-3 text-base font-bold leading-tight text-atlas-deep shadow-[0_6px_16px_var(--atlas-shadow)] transition hover:brightness-110 active:scale-[0.98] motion-reduce:transition-none';
// A way on: a line of the pass's small print, with an arrow
const WAY =
  'group grid w-full grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-2.5 rounded-md py-2 text-left text-base leading-tight text-atlas-cream transition-colors hover:text-atlas-gold-bright';
// A punched hole in the pass's edge, the page showing through
const PUNCH = 'absolute size-6 rounded-full bg-atlas-paper';

/**
 * Option 6 of the bucket list page's numbers card (16 Dec 2026, the user's wish: "draw another
 * few designs in the lab"): one boarding pass, as the sign-in pages' (BoardingPass): a gold
 * strip, from Someday to Done, the three numbers as its fields, the ways on as its small print;
 * and a stub torn off along a dashed line, punched where it tears, with how far the list is
 * ("Boarding 25%"), a barcode and "Add an experience". The same props as TicketsCard.
 */
function BoardingPassCard({ progress, yours, ownMap, mapHref, onAdd = null, onShowList }) {
  const { stats, done, percent } = cardNumbers(progress, yours);
  return (
    <div
      data-card-option='pass'
      data-bucket-stats=''
      data-bucket-progress={done}
      className='atlas-card grid w-full justify-self-center p-0 text-atlas-cream sm:grid-cols-[minmax(0,1fr)_16rem] lg:w-[calc(100%-4rem)] xl:w-3/4'
    >
      <div className='grid content-start'>
        <p className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 rounded-t-[17px] bg-linear-to-r from-atlas-gold-bright to-atlas-gold px-6 py-3 text-sm font-bold uppercase tracking-xl text-atlas-deep sm:rounded-tr-none'>
          <span>Boarding pass</span>
          <span className='grid grid-flow-col items-center gap-2'>
            Bucket list <FaPlane aria-hidden='true' className='size-4' />
          </span>
        </p>
        <div className='grid gap-6 px-6 py-6 sm:px-8'>
          {/* The route: from Someday to Done */}
          <p className='grid grid-cols-[auto_minmax(2rem,1fr)_auto] items-end gap-3'>
            <span className='grid gap-1'>
              <span className='text-2xs uppercase tracking-xl text-atlas-gold-muted'>From</span>
              <span className='text-2xl font-bold uppercase leading-none tracking-wide text-atlas-title sm:text-4xl'>Someday</span>
            </span>
            <span aria-hidden='true' className='grid grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] items-center gap-2 pb-2 text-atlas-gold'>
              <span className='border-t-2 border-dashed border-atlas-gold-muted' />
              <FaPlane className='size-5' />
              <span className='border-t-2 border-dashed border-atlas-gold-muted' />
            </span>
            <span className='grid gap-1 text-right'>
              <span className='text-2xs uppercase tracking-xl text-atlas-gold-muted'>To</span>
              <span className='text-2xl font-bold uppercase leading-none tracking-wide text-atlas-title sm:text-4xl'>Done</span>
            </span>
          </p>
          {/* The numbers as the pass's fields */}
          <ul aria-label='The list in numbers' className='grid grid-cols-3 border-y border-atlas-gold/30'>
            {stats.map((stat, index) => (
              <li key={stat.id} className={`grid content-start gap-1.5 py-4 ${index ? 'border-l border-atlas-gold/30 pl-3 sm:pl-5' : 'pr-3'}`}>
                <span className='text-2xs uppercase leading-snug tracking-wider text-atlas-gold-muted sm:text-xs'>{stat.lines.join(' ')}</span>
                <strong className='text-3xl font-bold leading-none tabular-nums lining-nums text-atlas-gold sm:text-5xl'>{stat.count}</strong>
              </li>
            ))}
          </ul>
          <ul className='grid gap-1 sm:grid-cols-3 sm:gap-4'>
            {cardWays({ ownMap, yours, mapHref, onShowList }).map((way) => (
              <li key={way.key} className='grid'>
                <Way way={way} className={WAY}>
                  <way.Icon className='h-5 w-auto text-atlas-gold' />
                  {way.label}
                  <PlaneArrow className='size-4 text-atlas-gold transition-transform group-hover:translate-x-1 motion-reduce:transition-none' />
                </Way>
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* The stub, torn off along the dashed line: under the pass on a phone, beside it from sm */}
      <div className='relative grid content-center gap-5 border-t-2 border-dashed border-atlas-gold-muted px-6 py-7 sm:border-l-2 sm:border-t-0'>
        <span aria-hidden='true' className={`${PUNCH} -left-3 -top-3 sm:-left-3`} />
        <span aria-hidden='true' className={`${PUNCH} -right-3 -top-3 sm:-bottom-3 sm:-left-3 sm:right-auto sm:top-auto`} />
        <p className='grid justify-items-center gap-1 text-center'>
          <span className='text-2xs uppercase tracking-xl text-atlas-gold-muted'>Boarding</span>
          <span className='text-5xl font-bold leading-none tabular-nums lining-nums text-atlas-title'>{percent}%</span>
          <span className='text-sm'>ticked off</span>
        </p>
        <span aria-hidden='true' className='atlas-barcode block h-12 w-full' />
        <AddButton onAdd={onAdd} className={STUB_ADD} />
      </div>
    </div>
  );
}

export default BoardingPassCard;
