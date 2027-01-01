import React from 'react';
// Icons
import { FaTag } from 'react-icons/fa';
// Utils
import { DEAL_NAME, dealLastDay, dealWhat } from '@/utils/plans/dealOffers';

/**
 * A special offer the signed-in account was sent (GET /billing's `deal`, HISTORY.md job 22) above the
 * plans, in the founding offer's look (PricingFoundingOffer): what it is and its last day.
 */
function PricingDealOffer({ deal }) {
  return (
    <div
      className='grid justify-items-center gap-2 rounded-2xl border border-atlas-gold bg-linear-to-r from-atlas-raised to-atlas-panel px-5 py-5 text-center shadow-paper outline outline-atlas-gold/70 outline-offset-[-6px] sm:px-8'
      data-deal-offer={deal.percentOff}
    >
      <span aria-hidden='true' className='grid size-10 place-items-center rounded-full bg-atlas-gold text-lg text-atlas-deep'>
        <FaTag />
      </span>
      <p className='grid justify-items-center gap-0.5 text-sm leading-relaxed text-atlas-cream'>
        <strong className='text-base font-semibold text-atlas-title sm:text-lg'>{DEAL_NAME}</strong>{' '}
        <span className='text-base font-semibold'>{dealWhat(deal)}.</span> <span>Until {dealLastDay(deal)}.</span>
      </p>
    </div>
  );
}

export default PricingDealOffer;
