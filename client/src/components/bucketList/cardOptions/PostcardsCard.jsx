import React from 'react';
// The airmail edges (.bucket-airmail)
import '@/styles/bucketList.css';
// Components
import { AddButton, Way } from './cardParts';
import { STAT_ICONS, cardNumbers, cardWays } from './cardData';

// Each postcard laid down at its own slight angle
const TILTS = ['-rotate-2', 'rotate-1', '-rotate-1'];
// Each card's greeting
const GREETINGS = { items: 'Wish you were here', done: 'Been there', left: 'Still to go' };

/** A postmark: two rings and the wavy lines that cancel a stamp. Drawn only. */
function Postmark({ className }) {
  return (
    <svg viewBox='0 0 80 40' aria-hidden='true' focusable='false' className={className} fill='none' stroke='currentColor' strokeWidth='1.4'>
      <circle cx='20' cy='20' r='16' />
      <circle cx='20' cy='20' r='11' strokeDasharray='2 2' />
      <path d='M38 12 q5 -4 10 0 t10 0 t10 0 t10 0' />
      <path d='M38 20 q5 -4 10 0 t10 0 t10 0 t10 0' />
      <path d='M38 28 q5 -4 10 0 t10 0 t10 0 t10 0' />
    </svg>
  );
}

/**
 * Option 9 of the bucket list page's numbers card (16 Dec 2026, the user's wish: "keep going and
 * do a few more"): three postcards on the page, each with an airmail edge (styles/bucketList.css
 * .bucket-airmail), a greeting, its number and words written on it, a stamp with the number's
 * icon, a postmark over it and the address lines; then "Add an experience" and the ways on as
 * airmail labels. The same props as TicketsCard.
 */
function PostcardsCard({ progress, yours, ownMap, mapHref, onAdd = null, onShowList }) {
  const { stats, done } = cardNumbers(progress, yours);
  return (
    <div data-card-option='postcards' data-bucket-stats='' data-bucket-progress={done} className='grid w-full gap-6 justify-self-center lg:w-[calc(100%-4rem)] xl:w-3/4'>
      <ul aria-label='The list in numbers' className='grid gap-5 sm:grid-cols-3 sm:gap-6'>
        {stats.map((stat, index) => {
          const Icon = STAT_ICONS[stat.id];
          return (
            <li key={stat.id} className={`bucket-airmail grid rounded-md p-1.5 shadow-[0_8px_16px_color-mix(in_srgb,var(--atlas-shadow)_45%,transparent)] ${TILTS[index]}`}>
              <span className='relative grid gap-3 rounded-sm bg-atlas-cream px-4 pb-4 pt-3 text-atlas-deep'>
                <span className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-2'>
                  <span aria-hidden='true' className='pt-1 text-sm italic leading-snug'>
                    {GREETINGS[stat.id]}
                  </span>
                  {/* The stamp, its perforated edge, the postmark over its corner */}
                  <span aria-hidden='true' className='relative grid size-12 place-items-center border-2 border-dotted border-(--atlas-red-top) bg-atlas-paper'>
                    <Icon className='h-6 w-auto text-(--atlas-red-top)' />
                    <Postmark className='absolute -left-9 top-3 h-6 w-auto text-atlas-night opacity-60' />
                  </span>
                </span>
                <span className='grid gap-1' data-bucket-stat={stat.id}>
                  <strong className='text-5xl font-bold leading-none tabular-nums lining-nums'>{stat.count}</strong>{' '}
                  <span className='text-base leading-snug'>{stat.lines.join(' ')}</span>
                </span>
                <span aria-hidden='true' className='grid gap-2.5 pt-1'>
                  <span className='border-b border-atlas-gold-muted/70' />
                  <span className='border-b border-atlas-gold-muted/70' />
                </span>
              </span>
            </li>
          );
        })}
      </ul>
      <div className='grid gap-3 sm:grid-cols-2 lg:grid-cols-[1.3fr_1fr_1fr_1fr]'>
        <AddButton onAdd={onAdd} />
        {cardWays({ ownMap, yours, mapHref, onShowList }).map((way) => (
          <Way key={way.key} way={way} className='bucket-airmail grid rounded-lg p-1 shadow-[0_4px_10px_var(--atlas-shadow)] transition hover:brightness-110'>
            <span className='grid h-full grid-flow-col items-center justify-center gap-2.5 rounded-md bg-atlas-cream px-4 py-2.5 text-base leading-tight text-atlas-deep'>
              <way.Icon className='h-6 w-auto shrink-0' />
              {way.label}
            </span>
          </Way>
        ))}
      </div>
    </div>
  );
}

export default PostcardsCard;
