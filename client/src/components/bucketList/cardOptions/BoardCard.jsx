import React from 'react';
// Icons
import { FaPlane } from 'react-icons/fa';
// Components
import { AddButton, Way } from './cardParts';
import { STAT_ICONS, cardNumbers, cardWays } from './cardData';

// Each number's status on the board, as a flight's
const STATUS = {
  items: { words: 'Scheduled', colour: 'text-atlas-muted' },
  done: { words: 'Landed', colour: 'text-atlas-good' },
  left: { words: 'Boarding', colour: 'text-atlas-gold-bright' },
};
// A gate: the card's other ways on, raised navy with a gold edge
const GATE =
  'grid grid-flow-col items-center justify-center gap-2.5 rounded-[0.7rem] border border-atlas-gold-muted bg-linear-to-b from-atlas-field to-atlas-raised px-4 py-3 text-base leading-tight text-atlas-cream shadow-[0_3px_8px_var(--atlas-shadow)] transition-colors hover:border-atlas-gold hover:text-atlas-gold-bright';

/**
 * Option 2 of the bucket list page's numbers card (16 Dec 2026, to pick from): a departures
 * board, as the map's "Flight delayed" screen's: the three numbers on flap tiles (flap-tile), each
 * row with its status (scheduled, landed, boarding); then "Add an experience" and the ways on as
 * gates. The same props as BucketJourney.
 */
function BoardCard({ progress, yours, ownMap, mapHref, onAdd = null, onShowList }) {
  const { stats, percent } = cardNumbers(progress, yours);
  return (
    <div data-card-option='board' className='atlas-card grid w-full gap-6 justify-self-center px-5 py-6 text-atlas-cream sm:px-8 lg:w-[calc(100%-4rem)] xl:w-3/4'>
      <div className='grid gap-3 rounded-lg border border-atlas-gold-muted bg-atlas-deep p-4 font-mono sm:p-5'>
        <p className='grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3 text-2xs font-bold uppercase tracking-xl text-atlas-gold sm:text-xs'>
          <FaPlane aria-hidden='true' className='size-4' />
          <span>Departures · Bucket list</span>
          <span className='text-atlas-gold-bright'>{percent}% boarded</span>
        </p>
        <span aria-hidden='true' className='h-px bg-atlas-gold-muted/50' />
        <ul aria-label='The list in numbers' className='grid gap-2.5'>
          {stats.map((stat) => {
            const Icon = STAT_ICONS[stat.id];
            const status = STATUS[stat.id];
            return (
              <li key={stat.id} className='grid grid-cols-[2rem_minmax(0,1fr)_auto] items-center gap-3 sm:grid-cols-[2.5rem_minmax(0,1fr)_auto_7rem] sm:gap-4'>
                <Icon className='h-6 w-auto justify-self-center text-atlas-gold sm:h-7' />
                <span className='text-sm uppercase tracking-wider sm:text-base'>{stat.lines.join(' ')}</span>
                <Flaps count={stat.count} />
                <span aria-hidden='true' className={`hidden text-xs font-bold uppercase tracking-xl sm:block ${status.colour}`}>
                  {status.words}
                </span>
              </li>
            );
          })}
        </ul>
      </div>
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

// A number on flap tiles, a digit each (read out as the number alone)
function Flaps({ count }) {
  return (
    <span className='grid grid-flow-col gap-0.5'>
      <span className='sr-only'>{count}</span>
      {[...String(count).padStart(2, '0')].map((digit, index) => (
        <span key={index} aria-hidden='true' className='flap-tile grid h-9 w-7 place-items-center text-xl font-bold text-atlas-gold-bright sm:h-11 sm:w-8 sm:text-2xl'>
          {digit}
        </span>
      ))}
    </span>
  );
}

export default BoardCard;
