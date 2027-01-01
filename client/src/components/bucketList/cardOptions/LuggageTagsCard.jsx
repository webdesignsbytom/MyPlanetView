import React from 'react';
// Components
import { AddButton, Way } from './cardParts';
import { STAT_ICONS, cardNumbers, cardWays } from './cardData';

// Each tag swings at its own angle from the rail
const SWINGS = ['-rotate-3', 'rotate-2', '-rotate-1'];
// Each tag's line, as a luggage tag's printed field
const KICKERS = { items: 'Destination', done: 'Arrived', left: 'Next stop' };
// A luggage tag's shape: its top corners cut off. Never on a button, as a clip-path hides its focus ring.
const TAG_SHAPE = '[clip-path:polygon(24%_0,76%_0,100%_12%,100%_100%,0_100%,0_12%)]';
// A way on: a navy tag on its side, its hole a dot of the page
const TAG_BUTTON =
  'grid grid-flow-col items-center justify-center gap-2.5 rounded-md rounded-l-2xl border border-atlas-gold-muted bg-linear-to-b from-atlas-raised to-atlas-deep py-3 pl-3 pr-5 text-base leading-tight text-atlas-cream shadow-[0_4px_12px_var(--atlas-shadow)] transition-colors hover:border-atlas-gold hover:text-atlas-gold-bright';

/**
 * Option 5 of the bucket list page's numbers card (16 Dec 2026, the user's wish: "draw another
 * few designs in the lab"): three navy luggage tags hanging on their strings from a gold rail,
 * each with its gold eyelet, a number and its words; then "Add an experience" and the ways on as
 * tags on their sides. The same props as TicketsCard.
 */
function LuggageTagsCard({ progress, yours, ownMap, mapHref, onAdd = null, onShowList }) {
  const { stats, done } = cardNumbers(progress, yours);
  return (
    <div data-card-option='tags' data-bucket-stats='' data-bucket-progress={done} className='grid w-full gap-8 justify-self-center lg:w-[calc(100%-4rem)] xl:w-3/4'>
      <div className='relative grid'>
        {/* The rail the tags hang from */}
        <span aria-hidden='true' className='absolute inset-x-0 top-0 h-1.5 rounded-full bg-linear-to-r from-atlas-gold-muted via-atlas-gold to-atlas-gold-muted shadow-[0_2px_4px_var(--atlas-shadow)]' />
        <ul aria-label='The list in numbers' className='grid grid-cols-3 gap-2 sm:gap-8'>
          {stats.map((stat, index) => {
            const Icon = STAT_ICONS[stat.id];
            return (
              <li key={stat.id} className={`grid origin-top justify-items-center ${SWINGS[index]}`}>
                {/* Its string, from the rail down to the eyelet */}
                <span aria-hidden='true' className='relative z-10 -mb-[2.1rem] h-[3.9rem] w-0.5 bg-atlas-gold-muted' />
                <span className='deckle-shadow grid w-full max-w-60'>
                  <span className={`grid justify-items-center gap-2 bg-linear-to-b from-atlas-raised to-atlas-deep px-2 pb-6 pt-5 text-center text-atlas-cream sm:px-5 ${TAG_SHAPE}`}>
                    {/* The eyelet: a gold ring with the page showing through */}
                    <span aria-hidden='true' className='size-6 rounded-full border-4 border-atlas-gold bg-atlas-paper' />
                    <span aria-hidden='true' className='hidden text-2xs uppercase tracking-xl text-atlas-gold-muted sm:block'>
                      {KICKERS[stat.id]}
                    </span>
                    <Icon className='h-7 w-auto text-atlas-gold sm:h-9' />
                    <span className='grid gap-1' data-bucket-stat={stat.id}>
                      <strong className='text-3xl font-bold leading-none tabular-nums lining-nums text-atlas-gold sm:text-5xl'>{stat.count}</strong>{' '}
                      <span className='text-xs leading-snug sm:text-base'>{stat.lines.join(' ')}</span>
                    </span>
                  </span>
                </span>
              </li>
            );
          })}
        </ul>
      </div>
      <div className='grid gap-3 sm:grid-cols-2 lg:grid-cols-[1.3fr_1fr_1fr_1fr]'>
        <AddButton onAdd={onAdd} />
        {cardWays({ ownMap, yours, mapHref, onShowList }).map((way) => (
          <Way key={way.key} way={way} className={TAG_BUTTON}>
            <span aria-hidden='true' className='size-2.5 rounded-full bg-atlas-paper ring-1 ring-atlas-gold-muted' />
            <way.Icon className='h-6 w-auto shrink-0 text-atlas-gold' />
            {way.label}
          </Way>
        ))}
      </div>
    </div>
  );
}

export default LuggageTagsCard;
