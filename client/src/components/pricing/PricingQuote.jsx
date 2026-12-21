import React from 'react';
// Data
import { FARE_CLASSES } from '@/utils/plans/fareClasses';
// Utils
import { quotePlanWords, quoteWho } from '@/utils/members/membersSay';
// Components
import { AFTER_TEAR, ClassStamp, TearLine } from './TicketParts';

/**
 * A member's quote on the Pricing page (utils/data/membersSayData.js): a big gold quote mark, their
 * words in italics, then who (19 Dec 2026, the user's design). Since 20 Dec 2026 (the user's wish:
 * "into our cool style and ticket theme") one of the page's tickets (styles/pricing.css
 * .pricing-ticket, navy in light mode and cream in dark): the quote mark and a barcode over the
 * words, then a tear line punched at both ends and the stub, who said it (`data-member-byline`:
 * their name and place over their plan in gold capitals, read as one line) beside their plan's
 * class stamp (Y, J, F, as the plans' tickets print it). The words take the room, so the stubs of
 * a row's tickets line up. The home page shows it too (components/home/HomeQuotes.jsx), so it
 * imports nothing heavy.
 */
function PricingQuote({ quote }) {
  return (
    <figure data-member-quote='' className='pricing-ticket relative grid h-full grid-rows-[1fr_auto] overflow-hidden rounded-2xl text-atlas-cream'>
      <div className='grid content-start gap-2 px-6 pb-6 pt-5 sm:px-7'>
        <span aria-hidden='true' className='grid grid-cols-[auto_auto] items-start justify-between gap-4'>
          <span className='h-8 text-6xl font-bold leading-none text-atlas-gold'>“</span>
          <span data-barcode='' className='atlas-barcode h-8 w-12' />
        </span>
        <blockquote className='text-lg italic leading-relaxed'>
          <p>“{quote.words}”</p>
        </blockquote>
      </div>
      <figcaption className={`${AFTER_TEAR} grid grid-cols-[minmax(0,1fr)_auto] items-center gap-4 px-6 py-4 sm:px-7`}>
        <TearLine />
        <span data-member-byline='' className='grid gap-1'>
          <span className='font-semibold'>{quoteWho(quote)}</span>
          <span className='sr-only'>, </span>
          <span className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>{quotePlanWords(quote)}</span>
        </span>
        <ClassStamp fareClass={FARE_CLASSES[quote.plan]} small />
      </figcaption>
    </figure>
  );
}

export default PricingQuote;
