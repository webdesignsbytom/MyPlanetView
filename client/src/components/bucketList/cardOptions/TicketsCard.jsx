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
// A way on: a navy pill, gold-edged
const PILL =
  'grid grid-flow-col items-center justify-center gap-2.5 rounded-full border border-atlas-gold-muted bg-linear-to-b from-atlas-raised to-atlas-deep px-5 py-3 text-base leading-tight shadow-[0_4px_12px_var(--atlas-shadow)] transition-colors hover:border-atlas-gold hover:text-atlas-gold-bright';

// The cream page's (navy tickets, gold numbers and icons, the pills' words cream) and its navy
// copy's, flipped (16 Dec 2026, the user's wishes): cream tickets (styles/bucketList.css under
// [data-bucket-look='navy']) with navy words, numbers and icons, the pills' words yellow
const TICKETS_LOOKS = {
  paper: { words: 'text-atlas-cream', kicker: 'text-atlas-gold-muted', count: 'text-atlas-gold', icon: 'text-atlas-gold', pill: `${PILL} text-atlas-cream` },
  navy: { words: 'text-atlas-deep', kicker: 'text-(--bucket-ink-muted)', count: 'text-atlas-deep', icon: 'text-atlas-deep', pill: `${PILL} text-atlas-gold` },
};

/**
 * The bucket list page's numbers card, Option 4 of its designs (16 Dec 2026, the user's wish:
 * "let me see option 4 on both pages of the bucket list"): no card round it, three tickets on the
 * page, punched at both ends (styles/bucketList.css .bucket-ticket), each a number with its icon
 * on a tear-off stub; then "Add an experience" and the ways on as pills. `look` 'paper' (the
 * cream page: navy tickets) or 'navy' (its navy copy: cream tickets). The same props and data-*
 * as BucketJourney (`data-bucket-stat`'s words the number and its lines alone).
 */
function TicketsCard({ progress, yours, ownMap, mapHref, onAdd = null, onShowList, look = 'paper' }) {
  const { stats } = cardNumbers(progress, yours);
  const colours = TICKETS_LOOKS[look] ?? TICKETS_LOOKS.paper;
  return (
    <div data-card-option='tickets' data-bucket-stats='' data-bucket-progress={progress?.done ?? 0} className='grid w-full gap-6 justify-self-center lg:w-3/4'>
      <ul aria-label='The list in numbers' className='grid gap-5 sm:grid-cols-3 sm:gap-6'>
        {stats.map((stat, index) => {
          const Icon = STAT_ICONS[stat.id];
          return (
            <li key={stat.id} className={`deckle-shadow ${TILTS[index]}`}>
              <div className={`bucket-ticket grid grid-cols-[4.5rem_minmax(0,1fr)] items-center ${colours.words}`}>
                <span aria-hidden='true' className='grid h-full place-items-center border-r-2 border-dashed border-atlas-gold-muted/70 py-5'>
                  <Icon className={`h-9 w-auto ${colours.icon}`} />
                </span>
                <span className='grid gap-1 px-5 py-4'>
                  <span aria-hidden='true' className={`text-2xs uppercase tracking-xl ${colours.kicker}`}>
                    {KICKERS[stat.id]}
                  </span>
                  <span className='grid gap-1' data-bucket-stat={stat.id}>
                    <strong className={`text-5xl font-bold leading-none tabular-nums lining-nums ${colours.count}`}>{stat.count}</strong>{' '}
                    <span className='text-base leading-snug'>{stat.lines.join(' ')}</span>
                  </span>
                </span>
              </div>
            </li>
          );
        })}
      </ul>
      <div className='grid gap-3 sm:grid-cols-2 lg:grid-cols-[1.3fr_1fr_1fr_1fr]' data-bucket-actions=''>
        <AddButton onAdd={onAdd} />
        {cardWays({ ownMap, yours, mapHref, onShowList }).map((way) => (
          <Way key={way.key} way={way} className={colours.pill}>
            <way.Icon className='h-6 w-auto shrink-0 text-atlas-gold' />
            {way.label}
          </Way>
        ))}
      </div>
    </div>
  );
}

export default TicketsCard;
