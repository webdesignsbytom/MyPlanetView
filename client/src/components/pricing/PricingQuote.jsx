import React from 'react';
// Utils
import { quoteByline } from '@/utils/members/membersSay';

/**
 * A member's quote on the Pricing page (utils/data/membersSayData.js): a big gold quote mark, their
 * words in italics, then who (19 Dec 2026, the user's design). On the cards' colours.
 */
function PricingQuote({ quote }) {
  return (
    <figure data-member-quote='' className='ticket-edge grid h-full content-between gap-3 rounded-2xl bg-atlas-panel px-6 py-5 text-atlas-cream'>
      <span aria-hidden='true' className='h-8 text-6xl font-bold leading-none text-atlas-gold'>
        “
      </span>
      <blockquote className='text-lg italic leading-relaxed'>
        <p>“{quote.words}”</p>
      </blockquote>
      <figcaption className='text-sm font-semibold text-atlas-gold'>{quoteByline(quote)}</figcaption>
    </figure>
  );
}

export default PricingQuote;
