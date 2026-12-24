import React from 'react';
// Icons
import { FiCheck, FiGrid, FiMinus } from 'react-icons/fi';
// Constants
import { DEFAULT_CURRENCY, PLANS, PLAN_IDS, planPrice } from '@/utils/constants/plans';
import { perMonthPrice } from '@/utils/plans/billing';
// Data
import { compareRowsFor } from '@/utils/data/pricingData';
// Components
import PricingHeading from './PricingHeading';

// One plan's value in a row: a gold tick, a quiet dash drawn as an icon (the site's words never use
// dashes) with its words for screen readers, or the value's own words
function CompareValue({ value }) {
  if (value === true) {
    return (
      <>
        <FiCheck aria-hidden='true' className='inline-block text-lg text-atlas-gold' />
        <span className='sr-only'>Included</span>
      </>
    );
  }
  if (value === false) {
    return (
      <>
        <FiMinus aria-hidden='true' className='inline-block text-lg opacity-50' />
        <span className='sr-only'>Not included</span>
      </>
    );
  }
  return value;
}

/**
 * "Compare the plans at a glance" (19 Dec 2026, the user's design): a table on a card, the plans'
 * names and prices across its head, the yearly price as a month as the cards show it (`yearly`:
 * each plan's price a year in pence, a founding or special offer's too; null for Economy; one not
 * given its usual price; 19 Dec 2026, the user's wish: the yearly price first), a
 * row per difference (utils/data/pricingData.js compareRows) with each plan's value. In the first render, as the
 * pre-rendered page has it; on a phone the words wrap, the table never wider than the screen.
 */
function PricingCompare({ yearly = {}, currency = DEFAULT_CURRENCY }) {
  // A plan not given is at its usual price
  const priceOf = (id) => (id in yearly ? yearly[id] : planPrice(id, 'YEAR', currency) || null);
  const rows = compareRowsFor(currency);
  return (
    <section aria-labelledby='pricing-compare-heading' className='grid gap-8' data-pricing-compare=''>
      <PricingHeading id='pricing-compare-heading' title='Compare the plans at a glance' />
      <div className='ticket-edge overflow-hidden rounded-2xl bg-atlas-panel text-atlas-cream'>
        <table className='pricing-table w-full table-fixed text-left text-xs sm:text-sm'>
          <caption className='sr-only'>What each plan gives, side by side</caption>
          <colgroup>
            <col className='w-[34%] sm:w-[37%]' />
            {PLAN_IDS.map((id) => (
              <col key={id} />
            ))}
          </colgroup>
          <thead className='bg-atlas-raised'>
            <tr>
              {/* As big as the plans' names beside it (21 Dec 2026, the user's wish: "it should be big
                  like the other titles"). On a phone narrower than about 385px both shrink only as far
                  as "Economy" needs to fit its column (24 Dec 2026, the user's wish: at 320 it ran out) */}
              <th scope='col' className='px-3 py-4 sm:px-6' data-compare-heading=''>
                <span className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-2'>
                  <FiGrid aria-hidden='true' className='hidden text-lg text-atlas-gold sm:block' />
                  <span className='text-[length:min(0.7rem,2.9vw)] font-bold uppercase leading-tight text-atlas-title sm:text-lg sm:tracking-wide'>What you get</span>
                </span>
              </th>
              {PLAN_IDS.map((id) => (
                <th key={id} scope='col' className='px-1 py-4 text-center sm:px-4' data-compare-plan={id}>
                  <span className='block text-[length:min(0.7rem,2.9vw)] font-bold uppercase leading-tight text-atlas-title sm:text-lg sm:tracking-wide'>{PLANS[id].name}</span>
                  <span className='block text-xs font-normal opacity-80' data-compare-price={id}>
                    {priceOf(id) ? (
                      <>
                        {perMonthPrice(priceOf(id), currency)} a month<span className='block'>paid yearly</span>
                      </>
                    ) : (
                      'Free'
                    )}
                  </span>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.id} data-compare-row={row.id}>
                <th scope='row' className='px-3 py-3 font-normal leading-snug sm:px-6'>
                  {row.label}
                </th>
                {row.values.map((value, at) => (
                  <td key={PLAN_IDS[at]} className='px-2 py-3 text-center leading-snug sm:px-4'>
                    <CompareValue value={value} />
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

export default PricingCompare;
