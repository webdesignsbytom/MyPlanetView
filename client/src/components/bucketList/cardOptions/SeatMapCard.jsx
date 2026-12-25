import React from 'react';
// Icons
import { FaPlane } from 'react-icons/fa';
// Components
import { AddButton, Way } from './cardParts';
import { cardNumbers, cardWays, seatPlan } from './cardData';

// A seat: its back rounded, gold once taken (done), an empty gold outline while free
const SEAT = 'block size-3.5 rounded-t-md rounded-b-sm border-2 sm:size-6';
const TAKEN = `${SEAT} border-atlas-gold bg-atlas-gold`;
const FREE = `${SEAT} border-atlas-gold-muted bg-atlas-raised`;
// Each number's key: the whole cabin, the seats taken, the seats free
const KEYS = { items: 'half', done: 'taken', left: 'free' };
// A way on: a raised navy button, gold-edged, as the departures board's gates
const GATE =
  'grid grid-flow-col items-center justify-center gap-2.5 rounded-[0.7rem] border border-atlas-gold-muted bg-linear-to-b from-atlas-field to-atlas-raised px-4 py-3 text-base leading-tight text-atlas-cream shadow-[0_3px_8px_var(--atlas-shadow)] transition-colors hover:border-atlas-gold hover:text-atlas-gold-bright';

/** A seat in the key, as the cabin's. */
function KeySeat({ kind }) {
  if (kind === 'half') {
    return (
      <span aria-hidden='true' className='grid grid-flow-col gap-0.5'>
        <span className={TAKEN} />
        <span className={FREE} />
      </span>
    );
  }
  return <span aria-hidden='true' className={kind === 'taken' ? TAKEN : FREE} />;
}

/**
 * Option 15 of the bucket list page's numbers card (16 Dec 2026, the user's wish: "i like the
 * first 4 best. can we make some more in that sort of style"): a plane's seat map, a seat for
 * each thing on the list (up to 24, then a seat for several), the seats of the things done gold,
 * the rest free; the three numbers as its key; then "Add an experience" and the ways on as gates.
 * The same props as TicketsCard.
 */
function SeatMapCard({ progress, yours, ownMap, mapHref, onAdd = null, onShowList }) {
  const { stats, items, done } = cardNumbers(progress, yours);
  const { perSeat, seats, taken } = seatPlan(items, done);
  // Window seats on each side of the aisle, filled front to back
  const rows = [0, 1].map((side) => Array.from({ length: seats }, (_, i) => i).filter((i) => i % 2 === side));
  return (
    <div data-card-option='seats' data-bucket-stats='' data-bucket-progress={done} className='atlas-card grid w-full gap-6 justify-self-center px-5 py-6 text-atlas-cream sm:px-8 lg:w-[calc(100%-4rem)] xl:w-3/4'>
      <p className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3 text-2xs font-bold uppercase tracking-xl text-atlas-gold sm:text-xs'>
        <FaPlane aria-hidden='true' className='size-4' />
        Seat map · Bucket list
      </p>
      {/* The cabin, its nose to the right: drawn only, the key says it in words */}
      <div aria-hidden='true' className='grid justify-items-center'>
        <div className='grid gap-2 rounded-l-[2.5rem] rounded-r-[5rem] border-2 border-atlas-gold-muted bg-atlas-deep py-4 pl-8 pr-14 sm:gap-3 sm:py-5 sm:pl-12 sm:pr-20'>
          {rows.map((row, side) => (
            <React.Fragment key={side}>
              {side ? <span className='border-t border-dashed border-atlas-gold-muted/60' /> : null}
              <span className='grid grid-flow-col justify-start gap-1 sm:gap-2' data-seat-row={side}>
                {row.map((i) => (
                  <span key={i} className={i < taken ? TAKEN : FREE} data-seat={i < taken ? 'taken' : 'free'} />
                ))}
              </span>
            </React.Fragment>
          ))}
        </div>
      </div>
      {perSeat > 1 ? <p className='text-center text-sm text-atlas-muted'>Each seat is {perSeat} things.</p> : null}
      <ul aria-label='The list in numbers' className='grid gap-3 sm:grid-cols-3 sm:gap-6'>
        {stats.map((stat) => (
          <li key={stat.id} className='grid grid-cols-[3.25rem_minmax(0,1fr)] items-center gap-3 sm:grid-cols-1 sm:justify-items-center sm:text-center'>
            <span className='grid justify-items-center'>
              <KeySeat kind={KEYS[stat.id]} />
            </span>
            <span className='grid gap-1' data-bucket-stat={stat.id}>
              <strong className='text-3xl font-bold leading-none tabular-nums lining-nums text-atlas-title sm:text-4xl'>{stat.count}</strong>{' '}
              <span className='text-sm leading-snug sm:text-base'>{stat.lines.join(' ')}</span>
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

export default SeatMapCard;
