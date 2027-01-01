import React from 'react';
// Components
import { AddButton, Way } from './cardParts';
import PlaneArrow from '@/components/common/PlaneArrow';
import { cardNumbers, cardWays } from './cardData';
import PassportCrest from '@/components/passport/PassportCrest';
import PassportChipMark from '@/components/passport/PassportChipMark';

// The cover's foil: the passport's gold (its crest reads --foil-light, --foil and --foil-dark)
const GOLD_FOIL = '[--foil-dark:var(--foil-gold-dark)] [--foil-light:var(--foil-gold-light)] [--foil:var(--foil-gold)]';
// A way on, beside the cover on the cream: a slim navy row with an arrow, as the stamps design's
const WAY =
  'group grid w-full grid-cols-[2rem_minmax(0,1fr)_auto] items-center gap-3 py-3 text-left text-lg leading-tight text-atlas-deep transition-colors hover:text-(--atlas-red-top)';

/**
 * Option 16 of the bucket list page's numbers card (16 Dec 2026, the user's wish: "i like the
 * first 4 best. can we make some more in that sort of style"): a passport's navy cover on the
 * cream page, as the passport page's own (its crest and the e-passport mark, PassportCrest and
 * PassportChipMark, in the gold foil), "Bucket list" and the three numbers stamped in gold on it;
 * beside it from `sm` "Add an experience" and the ways on as slim navy rows. The same props as
 * TicketsCard.
 */
function PassportCoverCard({ progress, yours, ownMap, mapHref, onAdd = null, onShowList }) {
  const { stats, done } = cardNumbers(progress, yours);
  return (
    <div
      data-card-option='cover'
      data-bucket-stats=''
      data-bucket-progress={done}
      className='grid w-full items-center gap-8 justify-self-center sm:grid-cols-[minmax(0,19rem)_minmax(0,1fr)] sm:gap-12 lg:w-[calc(100%-4rem)] xl:w-3/4'
    >
      {/* The cover: its spine on the left, a fine gold frame round it */}
      <div
        className={`grid w-full max-w-76 justify-items-center gap-4 justify-self-center rounded-l-md rounded-r-2xl border-l-8 border-atlas-deep bg-linear-to-br from-atlas-raised to-atlas-deep px-6 pb-7 pt-8 text-center text-atlas-gold shadow-[0_14px_28px_var(--atlas-shadow)] outline-1 outline-offset-[-12px] outline-atlas-gold/50 outline-solid ${GOLD_FOIL}`}
      >
        <span className='text-2xs font-bold uppercase tracking-[0.35em]'>Passport</span>
        <PassportCrest className='h-auto w-24' />
        <span className='text-xl font-bold uppercase tracking-[0.25em] text-atlas-gold-bright'>Bucket list</span>
        <ul aria-label='The list in numbers' className='grid w-full gap-2 border-y border-atlas-gold/40 py-3'>
          {stats.map((stat) => (
            <li key={stat.id} className='grid' data-bucket-stat={stat.id}>
              <span className='grid grid-cols-[3rem_minmax(0,1fr)] items-baseline gap-2 text-left'>
                <strong className='text-right text-3xl font-bold leading-none tabular-nums lining-nums text-atlas-gold-bright'>{stat.count}</strong>{' '}
                <span className='text-xs uppercase leading-snug tracking-wider'>{stat.lines.join(' ')}</span>
              </span>
            </li>
          ))}
        </ul>
        <PassportChipMark className='h-auto w-10' />
      </div>
      <div className='grid content-center gap-4'>
        <AddButton onAdd={onAdd} />
        <ul className='grid'>
          {cardWays({ ownMap, yours, mapHref, onShowList }).map((way) => (
            <li key={way.key} className='border-b border-atlas-gold-muted/60'>
              <Way way={way} className={WAY}>
                <way.Icon className='h-6 w-auto justify-self-center' />
                {way.label}
                <PlaneArrow className='size-5 transition-transform group-hover:translate-x-1 motion-reduce:transition-none' />
              </Way>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}

export default PassportCoverCard;
