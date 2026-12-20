import React from 'react';
// Icons
import { FiAward, FiCamera, FiCompass } from 'react-icons/fi';
// Data
import { FARE_CLASSES, choosePlan } from '@/utils/data/pricingData';
// Components
import PricingHeading from './PricingHeading';
import { AFTER_TEAR, IconStamp, TearLine } from './TicketParts';

const PLAN_ICONS = { FREE: FiCompass, REGULAR: FiCamera, PREMIUM: FiAward };

// Each stamp's tilt, as a rubber stamp pressed by hand
const TILTS = ['-rotate-12', 'rotate-6', '-rotate-6'];

/**
 * "Which plan is right for you?" (19 Dec 2026, the user's wish: more words explaining the plans,
 * for search engines and people deciding): its heading and a line on the page, then a ticket for
 * each plan saying who it suits, three side by side from lg. Since 20 Dec 2026 (the user's wish:
 * "these need restyling as well", in the page's ticket style) each is the plans' own ticket
 * (styles/pricing.css .pricing-ticket, navy in light mode and cream in dark): its icon as a tilted
 * gold rubber stamp, its fare class (Y, J, F, as the plans' tickets print it) and a barcode, its
 * h3, then a tear line punched at both ends and its words. From lg the three share their parent's
 * rows (subgrid), so their tear lines line up whatever each title's length.
 */
function PricingChoose() {
  return (
    <section aria-labelledby='pricing-choose-heading' className='grid gap-8' data-pricing-choose=''>
      <PricingHeading id='pricing-choose-heading' title={choosePlan.title} intro={choosePlan.intro} />
      <ul className='grid gap-6 lg:grid-cols-3'>
        {choosePlan.items.map(({ id, title, text }, index) => (
          <li
            key={id}
            data-choose-plan={id}
            className='pricing-ticket relative grid grid-rows-[auto_1fr] overflow-hidden rounded-2xl text-atlas-cream lg:row-span-2 lg:grid-rows-subgrid lg:gap-y-0'
          >
            <div className='grid content-start gap-4 px-6 pb-6 pt-7 sm:px-8'>
              <span className='grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-4' data-choose-head=''>
                <IconStamp icon={PLAN_ICONS[id]} tilt={TILTS[index % TILTS.length]} />
                <span aria-hidden='true' data-choose-fare={FARE_CLASSES[id]} className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>
                  Fare class {FARE_CLASSES[id]}
                </span>
                <span aria-hidden='true' data-barcode='' className='atlas-barcode h-9 w-14' />
              </span>
              <h3 className='text-xl font-bold leading-snug text-atlas-title sm:text-2xl'>{title}</h3>
            </div>
            <div className={`${AFTER_TEAR} px-6 pb-8 pt-6 sm:px-8`} data-choose-words=''>
              <TearLine />
              <p className='leading-relaxed'>{text}</p>
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}

export default PricingChoose;
