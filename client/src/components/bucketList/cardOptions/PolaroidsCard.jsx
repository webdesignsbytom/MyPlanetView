import React from 'react';
// Components
import { AddButton, Way } from './cardParts';
import { STAT_ICONS, cardNumbers, cardWays } from './cardData';

// Each photo stuck down at its own angle, its tape at its own
const TILTS = ['-rotate-3', 'rotate-2', '-rotate-1'];
const TAPES = ['-rotate-6', 'rotate-3', '-rotate-2'];
// A way on: a white print's edge, navy words
const PRINT =
  'grid grid-flow-col items-center justify-center gap-2.5 rounded-md bg-(--photo-white) px-4 py-3 text-base leading-tight text-atlas-deep shadow-[0_4px_10px_color-mix(in_srgb,var(--atlas-shadow)_55%,transparent)] transition hover:-translate-y-0.5 motion-reduce:transition-none';

/**
 * Option 11 of the bucket list page's numbers card (16 Dec 2026, the user's wish: "keep going and
 * do a few more"): three instant photos taped to the page, each picture navy with the number's
 * icon and the number in gold, its words written in the white edge under it; then "Add an
 * experience" and the ways on as white prints. The same props as TicketsCard.
 */
function PolaroidsCard({ progress, yours, ownMap, mapHref, onAdd = null, onShowList }) {
  const { stats, done } = cardNumbers(progress, yours);
  return (
    <div data-card-option='polaroids' data-bucket-stats='' data-bucket-progress={done} className='grid w-full gap-8 justify-self-center pt-3 lg:w-[calc(100%-4rem)] xl:w-3/4'>
      <ul aria-label='The list in numbers' className='grid grid-cols-3 gap-3 sm:gap-10'>
        {stats.map((stat, index) => {
          const Icon = STAT_ICONS[stat.id];
          return (
            <li key={stat.id} className={`relative grid w-full max-w-64 justify-self-center ${TILTS[index]}`}>
              {/* A strip of tape over its top */}
              <span aria-hidden='true' className={`absolute -top-3 left-1/2 z-10 h-6 w-16 -translate-x-1/2 bg-atlas-gold/45 sm:w-20 ${TAPES[index]}`} />
              <span className='grid gap-2 bg-(--photo-white) p-2 pb-4 shadow-[0_10px_18px_color-mix(in_srgb,var(--atlas-shadow)_50%,transparent)] sm:p-3 sm:pb-6' data-bucket-stat={stat.id}>
                <span className='grid aspect-square place-content-center justify-items-center gap-1 bg-linear-to-br from-atlas-raised to-atlas-deep sm:gap-2'>
                  <Icon className='h-6 w-auto text-atlas-gold sm:h-10' />
                  <strong className='text-3xl font-bold leading-none tabular-nums lining-nums text-atlas-gold sm:text-6xl'>{stat.count}</strong>
                </span>{' '}
                <span className='text-center text-xs italic leading-snug text-atlas-deep sm:text-lg'>{stat.lines.join(' ')}</span>
              </span>
            </li>
          );
        })}
      </ul>
      <div className='grid gap-3 sm:grid-cols-2 lg:grid-cols-[1.3fr_1fr_1fr_1fr]'>
        <AddButton onAdd={onAdd} />
        {cardWays({ ownMap, yours, mapHref, onShowList }).map((way) => (
          <Way key={way.key} way={way} className={PRINT}>
            <way.Icon className='h-6 w-auto shrink-0' />
            {way.label}
          </Way>
        ))}
      </div>
    </div>
  );
}

export default PolaroidsCard;
