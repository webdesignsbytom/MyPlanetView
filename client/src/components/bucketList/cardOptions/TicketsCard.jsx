import React from 'react';
// Its punched tickets (.bucket-ticket), drawn on the design lab too, away from the bucket list page
import '@/styles/bucketList.css';
// Components
import { AddButton, Way } from './cardParts';
import { STAT_ICONS, cardNumbers, cardWays } from './cardData';

// Each ticket laid down at its own slight angle
const TILTS = ['-rotate-1', 'rotate-1', '-rotate-[0.5deg]'];
// Each ticket's line along its top, as a ticket's class
const KICKERS = { items: 'Admit all', done: 'Used', left: 'Valid any day' };
// A way on: a navy pill on the cream, gold-edged, its words cream
const PILL =
  'grid grid-flow-col items-center justify-center gap-2.5 rounded-full border border-atlas-gold-muted bg-linear-to-b from-atlas-raised to-atlas-deep px-5 py-3 text-base leading-tight text-atlas-cream shadow-[0_4px_12px_var(--atlas-shadow)] transition-colors hover:border-atlas-gold hover:text-atlas-gold-bright';

/**
 * Option 4 of the bucket list page's numbers card (16 Dec 2026, to pick from): no card round it,
 * three navy tickets on the cream page, punched at both ends (styles/bucketList.css
 * .bucket-ticket), each a number in gold with its icon on a tear-off stub; then "Add an
 * experience" and the ways on as navy pills. The same props as BucketJourney.
 */
function TicketsCard({ progress, yours, ownMap, mapHref, onAdd = null, onShowList }) {
  const { stats } = cardNumbers(progress, yours);
  return (
    <div data-card-option='tickets' className='grid w-full gap-6 justify-self-center lg:w-3/4'>
      <ul aria-label='The list in numbers' className='grid gap-5 sm:grid-cols-3 sm:gap-6'>
        {stats.map((stat, index) => {
          const Icon = STAT_ICONS[stat.id];
          return (
            <li key={stat.id} className={`deckle-shadow ${TILTS[index]}`}>
              <div className='bucket-ticket grid grid-cols-[4.5rem_minmax(0,1fr)] items-center text-atlas-cream'>
                <span aria-hidden='true' className='grid h-full place-items-center border-r-2 border-dashed border-atlas-gold-muted/70 py-5'>
                  <Icon className='h-9 w-auto text-atlas-gold' />
                </span>
                <span className='grid gap-1 px-5 py-4'>
                  <span aria-hidden='true' className='text-2xs uppercase tracking-xl text-atlas-gold-muted'>
                    {KICKERS[stat.id]}
                  </span>
                  <strong className='text-5xl font-bold leading-none tabular-nums lining-nums text-atlas-gold'>{stat.count}</strong>{' '}
                  <span className='text-base leading-snug'>{stat.lines.join(' ')}</span>
                </span>
              </div>
            </li>
          );
        })}
      </ul>
      <div className='grid gap-3 sm:grid-cols-2 lg:grid-cols-[1.3fr_1fr_1fr_1fr]'>
        <AddButton onAdd={onAdd} />
        {cardWays({ ownMap, yours, mapHref, onShowList }).map((way) => (
          <Way key={way.key} way={way} className={PILL}>
            <way.Icon className='h-6 w-auto shrink-0 text-atlas-gold' />
            {way.label}
          </Way>
        ))}
      </div>
    </div>
  );
}

export default TicketsCard;
