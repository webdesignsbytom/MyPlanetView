import React from 'react';
// Icons
import { FaStar } from 'react-icons/fa6';
// Data
import { monthKey } from '@/utils/countries/countriesIndexWords';
import { MONTH_TONES } from '@/utils/countries/monthTones';
// Components
import PaperCard from '@/components/common/PaperCard';

/**
 * "Best, good or avoid" on the guides' index (19 Dec 2026): what a month's rating means, once,
 * here (the SEO playbook's C5: help text on one page), above the list whose compact strips use
 * them. Each rating as a guide's strip draws it, in words with its meaning beside it.
 */
function CountriesMonthKey() {
  return (
    <PaperCard title={monthKey.title} titleId='countries-key-heading' bodyClassName='gap-5' data-countries-month-key=''>
      <p className='leading-relaxed'>{monthKey.intro}</p>
      <dl className='grid gap-x-6 gap-y-4 sm:grid-cols-[auto_minmax(0,1fr)] sm:items-center'>
        {monthKey.ratings.map(({ rating, label, meaning }) => (
          <React.Fragment key={rating}>
            <dt data-month-rating={rating}>
              <span
                className={`inline-grid w-24 grid-flow-col items-center justify-center gap-1.5 rounded-md border px-3 py-2 text-xs font-semibold uppercase tracking-wide ${
                  MONTH_TONES[rating]
                } ${rating === 'avoid' ? 'line-through' : ''}`}
              >
                {rating === 'best' ? <FaStar aria-hidden='true' /> : null}
                {label}
              </span>
            </dt>
            <dd className='leading-relaxed'>{meaning}</dd>
          </React.Fragment>
        ))}
      </dl>
    </PaperCard>
  );
}

export default CountriesMonthKey;
