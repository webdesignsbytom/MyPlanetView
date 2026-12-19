import React from 'react';
// Icons
import { FiAward, FiCamera, FiCompass } from 'react-icons/fi';
// Data
import { choosePlan } from '@/utils/data/pricingData';
// Components
import PricingHeading from './PricingHeading';

const PLAN_ICONS = { FREE: FiCompass, REGULAR: FiCamera, PREMIUM: FiAward };

/**
 * "Which plan is right for you?" (19 Dec 2026, the user's wish: more words explaining the plans,
 * for search engines and people deciding): its heading and a line on the page, then a card for each
 * plan saying who it suits, its icon in a gold ring, three side by side from lg.
 */
function PricingChoose() {
  return (
    <section aria-labelledby='pricing-choose-heading' className='grid gap-8' data-pricing-choose=''>
      <PricingHeading id='pricing-choose-heading' title={choosePlan.title} intro={choosePlan.intro} />
      <ul className='grid gap-6 lg:grid-cols-3'>
        {choosePlan.items.map(({ id, title, text }) => {
          const Icon = PLAN_ICONS[id];
          return (
            <li key={id} data-choose-plan={id} className='ticket-edge grid content-start gap-3 rounded-2xl bg-atlas-panel p-6 text-atlas-cream sm:px-10 sm:py-8 lg:p-8'>
              <span aria-hidden='true' className='grid size-12 place-items-center rounded-full border border-atlas-gold text-xl text-atlas-gold'>
                {Icon ? <Icon /> : null}
              </span>
              <h3 className='text-xl font-bold leading-snug text-atlas-title sm:text-2xl'>{title}</h3>
              <p className='leading-relaxed'>{text}</p>
            </li>
          );
        })}
      </ul>
    </section>
  );
}

export default PricingChoose;
