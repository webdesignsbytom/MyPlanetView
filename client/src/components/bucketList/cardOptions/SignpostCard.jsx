import React from 'react';
// The wood and the arrow boards (.bucket-wood, .bucket-arrow-left, .bucket-arrow-right)
import '@/styles/bucketList.css';
// Components
import { AddButton, Way } from './cardParts';
import { STAT_ICONS, cardNumbers, cardWays } from './cardData';

// Each board's way and how it was nailed on: alternate sides, each a little askew
const BOARDS = {
  items: { arrow: 'bucket-arrow-right pl-5 pr-12', lay: 'rotate-1' },
  done: { arrow: 'bucket-arrow-left pl-12 pr-5', lay: '-rotate-2' },
  left: { arrow: 'bucket-arrow-right pl-5 pr-12', lay: 'rotate-[0.5deg]' },
};
// A way on: a plank of the same wood
const PLANK =
  'bucket-wood grid grid-flow-col items-center justify-center gap-2.5 rounded-md border border-(--atlas-ring-dark) px-4 py-3 text-base leading-tight text-atlas-cream shadow-[0_4px_10px_var(--atlas-shadow)] transition hover:brightness-125';

/**
 * Option 10 of the bucket list page's numbers card (16 Dec 2026, the user's wish: "keep going and
 * do a few more"): a wooden signpost, a "Bucket list" sign on top of its post and the three
 * numbers on arrow boards nailed to it, pointing this way and that (styles/bucketList.css
 * .bucket-wood, .bucket-arrow-left and -right); beside it from `lg` "Add an experience" and the
 * ways on as planks of the same wood. The same props as TicketsCard.
 */
function SignpostCard({ progress, yours, ownMap, mapHref, onAdd = null, onShowList }) {
  const { stats, done } = cardNumbers(progress, yours);
  return (
    <div
      data-card-option='signpost'
      data-bucket-stats=''
      data-bucket-progress={done}
      className='grid w-full items-center gap-8 justify-self-center lg:w-[calc(100%-4rem)] xl:w-3/4 lg:grid-cols-[minmax(0,1fr)_17rem]'
    >
      <div className='relative grid justify-items-center gap-3 pb-6'>
        {/* The post, into the ground */}
        <span aria-hidden='true' className='bucket-wood absolute inset-y-0 left-1/2 w-6 -translate-x-1/2 rounded-t-md border-x border-(--atlas-ring-dark)' />
        <span aria-hidden='true' className='bucket-wood relative rounded-md border border-(--atlas-ring-dark) px-5 py-2 text-sm font-bold uppercase tracking-xl text-atlas-gold shadow-[0_4px_8px_var(--atlas-shadow)]'>
          Bucket list
        </span>
        <ul aria-label='The list in numbers' className='relative grid w-full max-w-md gap-3'>
          {stats.map((stat) => {
            const Icon = STAT_ICONS[stat.id];
            const board = BOARDS[stat.id];
            return (
              <li key={stat.id} className={`deckle-shadow grid ${board.lay}`}>
                <span className={`bucket-wood grid grid-cols-[auto_minmax(0,1fr)] items-center gap-4 py-3 text-atlas-cream ${board.arrow}`}>
                  <Icon className='h-8 w-auto text-atlas-gold' />
                  <span className='grid grid-cols-[auto_minmax(0,1fr)] items-baseline gap-3' data-bucket-stat={stat.id}>
                    <strong className='text-4xl font-bold leading-none tabular-nums lining-nums text-atlas-gold'>{stat.count}</strong>{' '}
                    <span className='text-base leading-snug'>{stat.lines.join(' ')}</span>
                  </span>
                </span>
              </li>
            );
          })}
        </ul>
      </div>
      <div className='grid gap-3 sm:grid-cols-2 lg:grid-cols-1'>
        <AddButton onAdd={onAdd} />
        {cardWays({ ownMap, yours, mapHref, onShowList }).map((way) => (
          <Way key={way.key} way={way} className={PLANK}>
            <way.Icon className='h-6 w-auto shrink-0 text-atlas-gold' />
            {way.label}
          </Way>
        ))}
      </div>
    </div>
  );
}

export default SignpostCard;
