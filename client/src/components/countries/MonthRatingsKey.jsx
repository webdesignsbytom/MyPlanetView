import React from 'react';
// Icons
import { FaStar } from 'react-icons/fa6';
// Utils
import { RATINGS, RATING_LABELS, RATING_MEANINGS } from '@/utils/countries/countryContent';
import { MONTH_TONES } from '@/utils/countries/monthTones';

// Half circles punched where the perforation meets the ticket's edge, showing the page's ground
const NOTCH = 'absolute size-5 rounded-full border border-atlas-gold atlas-leather';

// A rating's tile, drawn as a guide's strip draws a month but larger: best with its star, avoid with
// a line through it. Decorative: its word under it says the rating
function RatingTile({ rating }) {
  return (
    <span aria-hidden='true' data-key-tile={rating} className={`grid h-14 w-20 place-items-center rounded-lg border text-xl ${MONTH_TONES[rating]}`}>
      {rating === 'best' ? <FaStar className='text-(--atlas-gold-bright)' /> : null}
      {rating === 'avoid' ? <span className='h-0.5 w-8 rounded-full bg-current' /> : null}
    </span>
  );
}

/**
 * What a month's rating means, as a ticket's stub (`stub-ticket`): behind a dashed perforation
 * punched at both ends, the three ratings side by side from md (one under the other before),
 * parted by dashed lines, each a large tile drawn as a guide's strip draws that month, its word
 * (avoid crossed out) and what it means. The guides' index's key and a guide's "Month by month"
 * card (21 Dec 2026). `children` go under the ratings, behind a dashed line of their own (a
 * guide's month pages; nothing shows when they draw nothing). The rest go on the list.
 */
function MonthRatingsKey({ children = null, ...listProps }) {
  return (
    // The notches outside the list: a dl holds only its terms and their meanings
    <div className='stub-ticket-stub relative grid border-t-2 border-dashed'>
      <span aria-hidden='true' className={`${NOTCH} -left-2.5 -top-2.5`} />
      <span aria-hidden='true' className={`${NOTCH} -right-2.5 -top-2.5`} />
      <dl className='grid md:grid-cols-3' {...listProps}>
        {RATINGS.map((rating, index) => (
          <div
            key={rating}
            className={`grid content-start justify-items-center gap-3 px-6 py-8 text-center sm:px-8 ${
              index ? 'border-t-2 border-dashed border-atlas-gold-muted md:border-l-2 md:border-t-0' : ''
            }`}
            data-month-key-rating={rating}
          >
            <RatingTile rating={rating} />
            <dt data-month-rating={rating} className='text-base font-bold uppercase tracking-xl text-atlas-gold'>
              <span className={`inline-grid grid-flow-col items-center gap-1.5 ${rating === 'avoid' ? 'line-through' : ''}`}>
                {rating === 'best' ? <FaStar aria-hidden='true' className='text-sm' /> : null}
                {RATING_LABELS[rating]}
              </span>
            </dt>
            <dd className='max-w-xs text-sm leading-relaxed'>{RATING_MEANINGS[rating]}</dd>
          </div>
        ))}
      </dl>
      {children ? (
        <div className='grid border-t-2 border-dashed border-atlas-gold-muted px-6 py-7 empty:hidden sm:px-10' data-month-key-more=''>
          {children}
        </div>
      ) : null}
    </div>
  );
}

export default MonthRatingsKey;
