import React from 'react';
// Icons
import { FaStar } from 'react-icons/fa6';
// Utils
import { MONTH_NAMES, MONTH_SHORT, RATING_LABELS } from '@/utils/countries/countryContent';
import { MONTH_TONES } from '@/utils/countries/monthTones';

// Every month also says its rating in words (and best has a star), so nothing rests on colour
// alone; the colours are utils/countries/monthTones.js, shared with the guides' index's key
const TONES = MONTH_TONES;

/**
 * Twelve months, each best, good or avoid, as a list a screen reader reads in full
 * ("January: Good"). Four to a row on phones (20 Dec 2026, the user's wish: a guide's months
 * "need a bit better style and layout"; six to a row, "MAR" and "AUG" touched their tiles' edges),
 * all twelve in a row from sm up.
 * `compact`: a small strip for a region or the index, hidden from assistive tech, so the
 * caller must say the same in words beside it (MonthStripSummary).
 */
function MonthStrip({ months, label, compact = false }) {
  if (compact) {
    return (
      <ol aria-hidden='true' className='grid max-w-md grid-cols-12 gap-0.5'>
        {months.map((rating, index) => (
          <li
            key={MONTH_NAMES[index]}
            className={`grid h-6 place-items-center rounded-sm border text-2xs font-semibold ${TONES[rating]} ${
              rating === 'avoid' ? 'line-through' : ''
            }`}
          >
            {MONTH_SHORT[index].charAt(0)}
          </li>
        ))}
      </ol>
    );
  }

  // A best month's star beside its word (in a phone's six to a row it was squeezed to a dot, 19
  // Dec 2026; four to a row have the room); an avoid month's name struck through, as on the
  // compact strip
  return (
    <ol aria-label={label} className='grid grid-cols-4 gap-2 sm:grid-cols-12' data-month-strip=''>
      {months.map((rating, index) => (
        <li
          key={MONTH_NAMES[index]}
          data-month={rating}
          className={`grid min-w-0 justify-items-center gap-1 rounded-lg border px-1 py-2.5 text-center ${TONES[rating]}`}
        >
          <span
            aria-hidden='true'
            className={`font-travel text-lg uppercase leading-none tracking-wide ${rating === 'avoid' ? 'line-through' : ''}`}
          >
            {MONTH_SHORT[index]}
          </span>
          <span className='sr-only'>{MONTH_NAMES[index]}: </span>
          <span className='grid grid-flow-col items-center gap-1 text-2xs font-semibold uppercase tracking-wide'>
            {rating === 'best' ? <FaStar aria-hidden='true' className='text-(--atlas-gold-bright)' data-best-star='' /> : null}
            {RATING_LABELS[rating]}
          </span>
        </li>
      ))}
    </ol>
  );
}

export default MonthStrip;
