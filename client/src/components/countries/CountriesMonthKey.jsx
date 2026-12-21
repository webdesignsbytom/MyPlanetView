import React from 'react';
// Icons
import { FiCalendar } from 'react-icons/fi';
// Data
import { monthKey } from '@/utils/countries/countriesIndexWords';
// Components
import MonthRatingsKey from './MonthRatingsKey';
import StampHeading from './StampHeading';
// Styles: the ticket's (stub-ticket)
import '@/styles/stubTicket.css';

/**
 * "Best, good or avoid" on the guides' index (19 Dec 2026): what a month's rating means, once,
 * here (the SEO playbook's C5: help text on one page), above the list whose compact strips use
 * them. Since 20 Dec 2026 (the user's wish: "this needs restyling on the country page") a ticket
 * as the finder above it is (`stub-ticket`, cream in dark mode): its heading beside a calendar on a
 * gold rubber stamp, a gold rule, what the ratings are for; then the ratings as its stub
 * (MonthRatingsKey, which a guide's "Month by month" card shares).
 */
function CountriesMonthKey() {
  return (
    <section aria-labelledby='countries-key-heading' data-countries-month-key='' className='stub-ticket relative grid overflow-hidden'>
      <div className='grid gap-6 px-6 py-8 sm:px-10 sm:py-10'>
        <StampHeading icon={FiCalendar} id='countries-key-heading' kicker={monthKey.kicker} title={monthKey.title} />
        <span aria-hidden='true' className='atlas-rule h-px' />
        <p className='max-w-prose leading-relaxed'>{monthKey.intro}</p>
      </div>
      <MonthRatingsKey data-countries-month-ratings='' />
    </section>
  );
}

export default CountriesMonthKey;
