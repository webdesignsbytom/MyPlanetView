import React from 'react';
// Icons
import { FiEyeOff } from 'react-icons/fi';
// Data
import { adFreeStamps, adsLine } from '@/utils/data/pricingData';
// Components
import { AdFreeStamp } from '@/components/pricing/PricingStamps';
import { TICKET_LABEL } from '@/components/pricing/TicketParts';

// A punched notch where the stub's perforation meets the ticket's edge, its look TearLine's
const NOTCH = 'absolute z-10 size-5 rounded-full border border-atlas-gold atlas-leather';

/**
 * The line about ads under the plans' tickets (20 Dec 2026, the user's wish: "needs a little more
 * style and a stamp for each class"), a ticket as they are (styles/pricing.css .pricing-ticket): a
 * printed label row ("Ad free", the two fare classes), the eye struck through in the founding
 * offer's gold well (19 Dec 2026, the user's wish) beside the line, its first sentence large; then,
 * behind a dashed perforation punched at both ends, a stub with a gold rubber stamp for each class
 * (AdFreeStamp: Business Class "for you, on any map", First Class "for anyone who looks"). The stub
 * is under the words, its perforation across, until lg; beside them, its perforation down, from lg.
 * Not an article or a heading: the plans' section's own line.
 */
function PricingAdFree() {
  return (
    <div className='pricing-ticket relative grid overflow-hidden rounded-2xl text-atlas-cream lg:grid-cols-[minmax(0,1fr)_auto]' data-pricing-ads=''>
      <div className='grid content-center gap-4 px-6 pb-6 pt-7 sm:px-8 lg:py-8'>
        <p aria-hidden='true' className={`grid grid-cols-[minmax(0,1fr)_auto] gap-3 ${TICKET_LABEL}`}>
          <span>Ad free</span>
          <span>Fare classes J · F</span>
        </p>
        <div className='grid grid-cols-[auto_minmax(0,1fr)] items-start gap-4 sm:gap-5'>
          <span aria-hidden='true' className='grid size-10 place-items-center rounded-full bg-atlas-gold text-lg text-atlas-deep' data-pricing-ads-icon=''>
            <FiEyeOff />
          </span>
          <p className='text-sm leading-relaxed' data-pricing-ads-words=''>
            <strong className='block text-lg font-bold leading-snug text-atlas-title sm:text-xl'>{adsLine.lead}</strong>{' '}
            <span className='mt-2 block'>{adsLine.text}</span>
          </p>
        </div>
      </div>

      {/* The stub: across under the words until lg, down beside them from lg */}
      <div
        aria-hidden='true'
        className='relative grid grid-cols-[repeat(2,minmax(0,10rem))] items-center justify-center gap-4 border-t border-dashed border-atlas-gold-muted px-6 py-6 sm:px-8 lg:w-[24rem] lg:border-l lg:border-t-0 lg:py-8'
        data-pricing-ads-stub=''
      >
        <span data-ticket-notch='' className={`${NOTCH} -left-2.5 -top-2.5`} />
        <span data-ticket-notch='' className={`${NOTCH} -right-2.5 -top-2.5 lg:right-auto lg:top-auto lg:-bottom-2.5 lg:-left-2.5`} />
        {adFreeStamps.map((stamp, index) => (
          <span key={stamp.planId} className={`w-full max-w-40 ${index ? 'translate-y-2' : '-translate-y-1'}`}>
            <AdFreeStamp planId={stamp.planId} top={stamp.top} foot={stamp.foot} tilt={stamp.tilt} />
          </span>
        ))}
      </div>
    </div>
  );
}

export default PricingAdFree;
