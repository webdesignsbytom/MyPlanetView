import React from 'react';
// Utils
import { quoteByline } from '@/utils/members/membersSay';

/** A member's quote on the Pricing page (utils/data/membersSayData.js): their words, then who. */
function PricingQuote({ quote }) {
  return (
    <figure data-member-quote='' className='grid h-full content-between gap-3 rounded-xl border border-atlas-gold/40 bg-atlas-deep px-5 py-4'>
      <blockquote className='text-lg italic leading-relaxed text-atlas-cream'>
        <p>“{quote.words}”</p>
      </blockquote>
      <figcaption className='text-sm text-atlas-gold'>{quoteByline(quote)}</figcaption>
    </figure>
  );
}

export default PricingQuote;
