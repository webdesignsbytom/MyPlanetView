import React from 'react';
// Icons
import { FaStar } from 'react-icons/fa6';
import { FiCalendar } from 'react-icons/fi';
// Data
import { monthKey } from '@/utils/countries/countriesIndexWords';
import { MONTH_TONES } from '@/utils/countries/monthTones';
// Styles: the ticket's (stub-ticket)
import '@/styles/stubTicket.css';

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
 * "Best, good or avoid" on the guides' index (19 Dec 2026): what a month's rating means, once,
 * here (the SEO playbook's C5: help text on one page), above the list whose compact strips use
 * them. Since 20 Dec 2026 (the user's wish: "this needs restyling on the country page") a ticket
 * as the finder above it is (`stub-ticket`, cream in dark mode): its heading beside a calendar on a
 * gold rubber stamp, a gold rule, what the ratings are for; then, behind a dashed perforation
 * punched at both ends, the three ratings side by side from md (one under the other before),
 * parted by dashed lines, each a large tile drawn as a guide's strip draws that month, its word
 * (avoid crossed out) and what it means.
 */
function CountriesMonthKey() {
  return (
    <section aria-labelledby='countries-key-heading' data-countries-month-key='' className='stub-ticket relative grid overflow-hidden'>
      <div className='grid gap-6 px-6 py-8 sm:px-10 sm:py-10'>
        <header className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-4'>
          <span
            aria-hidden='true'
            className='grid size-12 -rotate-12 place-items-center rounded-full border-4 border-double border-atlas-gold text-lg text-atlas-gold sm:size-14 sm:text-xl'
          >
            <FiCalendar />
          </span>
          <div className='grid gap-1'>
            <p className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>{monthKey.kicker}</p>
            <h2 id='countries-key-heading' className='text-2xl font-bold uppercase leading-tight tracking-wide sm:text-3xl'>
              {monthKey.title}
            </h2>
          </div>
        </header>
        <span aria-hidden='true' className='atlas-rule h-px' />
        <p className='max-w-prose leading-relaxed'>{monthKey.intro}</p>
      </div>
      {/* The notches outside the list: a dl holds only its terms and their meanings */}
      <div className='stub-ticket-stub relative grid border-t-2 border-dashed'>
        <span aria-hidden='true' className={`${NOTCH} -left-2.5 -top-2.5`} />
        <span aria-hidden='true' className={`${NOTCH} -right-2.5 -top-2.5`} />
        <dl className='grid md:grid-cols-3' data-countries-month-ratings=''>
        {monthKey.ratings.map(({ rating, label, meaning }, index) => (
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
                {label}
              </span>
            </dt>
            <dd className='max-w-xs text-sm leading-relaxed'>{meaning}</dd>
          </div>
        ))}
        </dl>
      </div>
    </section>
  );
}

export default CountriesMonthKey;
