import React from 'react';
// The ribbons and the medals' metal (.bucket-ribbon, .bucket-medal-*)
import '@/styles/bucketList.css';
// Components
import { AddButton, Way } from './cardParts';
import { cardNumbers, cardWays } from './cardData';

// Each number's medal: the list silver, the things done gold (raised a little, as a winner's),
// what's still to explore bronze
const MEDALS = {
  items: { metal: 'bucket-medal-silver', size: 'size-20 sm:size-28', lay: 'sm:mt-6' },
  done: { metal: 'bucket-medal-gold', size: 'size-24 sm:size-32', lay: '' },
  left: { metal: 'bucket-medal-bronze', size: 'size-20 sm:size-28', lay: 'sm:mt-6' },
};
// A way on: cream with a gold edge, as a medal's case
const CASE =
  'grid grid-flow-col items-center justify-center gap-2.5 rounded-lg border-2 border-atlas-gold-muted bg-atlas-cream px-4 py-3 text-base leading-tight text-atlas-deep shadow-[0_4px_10px_color-mix(in_srgb,var(--atlas-shadow)_55%,transparent)] transition-colors hover:border-atlas-deep';

/**
 * Option 12 of the bucket list page's numbers card (16 Dec 2026, the user's wish: "keep going and
 * do a few more"): three medals hanging on striped navy and gold ribbons, the list silver, the
 * things done gold and raised, what's still to explore bronze (the medals' own fixed metals,
 * styles/bucketList.css .bucket-medal-*), each number on its medal and its words under it; then
 * "Add an experience" and the ways on as cream cases. The same props as TicketsCard.
 */
function MedalsCard({ progress, yours, ownMap, mapHref, onAdd = null, onShowList }) {
  const { stats, done } = cardNumbers(progress, yours);
  return (
    <div data-card-option='medals' data-bucket-stats='' data-bucket-progress={done} className='grid w-full gap-8 justify-self-center lg:w-[calc(100%-4rem)] xl:w-3/4'>
      <ul aria-label='The list in numbers' className='grid grid-cols-3 items-start gap-2 sm:gap-8'>
        {stats.map((stat) => {
          const medal = MEDALS[stat.id];
          return (
            <li key={stat.id} className={`grid justify-items-center ${medal.lay}`} data-bucket-stat={stat.id}>
              {/* Its ribbon, narrowing to the medal's ring */}
              <span aria-hidden='true' className='bucket-ribbon block h-14 w-16 sm:h-20 sm:w-24' />
              <span className={`-mt-1 grid place-items-center rounded-full border-4 shadow-[0_8px_14px_color-mix(in_srgb,var(--atlas-shadow)_55%,transparent)] ${medal.metal} ${medal.size}`}>
                <strong className='text-3xl font-bold leading-none tabular-nums lining-nums text-atlas-deep sm:text-5xl'>{stat.count}</strong>
              </span>{' '}
              <span className='pt-3 text-center text-xs leading-snug text-atlas-deep sm:text-base'>{stat.lines.join(' ')}</span>
            </li>
          );
        })}
      </ul>
      <div className='grid gap-3 sm:grid-cols-2 lg:grid-cols-[1.3fr_1fr_1fr_1fr]'>
        <AddButton onAdd={onAdd} />
        {cardWays({ ownMap, yours, mapHref, onShowList }).map((way) => (
          <Way key={way.key} way={way} className={CASE}>
            <way.Icon className='h-6 w-auto shrink-0' />
            {way.label}
          </Way>
        ))}
      </div>
    </div>
  );
}

export default MedalsCard;
