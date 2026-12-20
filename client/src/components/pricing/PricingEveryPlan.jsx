import React from 'react';
// Icons
import { FiDownload, FiEye, FiLock, FiMonitor } from 'react-icons/fi';
// Data
import { DEFAULT_CURRENCY } from '@/utils/constants/plans';
import { everyPlanFeatures, everyPlanHighlights, pricingNotesFor } from '@/utils/data/pricingData';
// Components
import PricingFeature from '@/components/pricing/PricingFeature';
import PricingHeading from './PricingHeading';

const HIGHLIGHT_ICONS = { private: FiLock, anywhere: FiMonitor, data: FiDownload, viewers: FiEye };

/**
 * What comes with every plan (19 Dec 2026, the user's design: "What every plan includes", four of
 * them side by side, each with its icon, fine gold lines between), then on the same card the whole
 * list, two columns from md, and the small print.
 */
function PricingEveryPlan({ currency = DEFAULT_CURRENCY }) {
  const pricingNotes = pricingNotesFor(currency);
  return (
    <section aria-labelledby='pricing-every-plan-heading' className='grid gap-8' data-pricing-every-plan=''>
      <PricingHeading id='pricing-every-plan-heading' title='What every plan includes' />
      <div className='ticket-edge grid gap-8 rounded-2xl bg-atlas-panel p-6 text-atlas-cream sm:p-10'>
        <ul className='grid gap-6 sm:grid-cols-2 lg:grid-cols-4 lg:gap-0' data-every-plan-highlights=''>
          {everyPlanHighlights.map(({ id, title, text }) => {
            const Icon = HIGHLIGHT_ICONS[id];
            return (
              <li
                key={id}
                data-every-plan-highlight={id}
                className='grid grid-cols-[auto_minmax(0,1fr)] items-start gap-x-4 gap-y-1 lg:border-l lg:border-atlas-gold/30 lg:px-6 lg:first:border-l-0 lg:first:pl-0'
              >
                <span aria-hidden='true' className='row-span-2 text-3xl text-atlas-gold'>
                  {Icon ? <Icon /> : null}
                </span>
                <h3 className='font-bold leading-snug text-atlas-title'>{title}</h3>
                <p className='text-sm leading-relaxed opacity-90'>{text}</p>
              </li>
            );
          })}
        </ul>

        {/* A size smaller than the page's words (20 Dec 2026, the user's wish: "Reduce the text size
            of these lists by 1") */}
        <ul className='grid gap-3 border-t border-dashed border-atlas-gold/40 pt-8 text-sm md:grid-cols-2 md:gap-x-10' data-every-plan-features=''>
          {everyPlanFeatures.map((feature) => (
            <PricingFeature key={feature.text} feature={feature} />
          ))}
        </ul>

        <section aria-labelledby='pricing-notes-heading' className='grid gap-2 border-t border-dashed border-atlas-gold/40 pt-6'>
          <h3 id='pricing-notes-heading' className='text-xl font-bold leading-tight text-atlas-title'>
            The small print
          </h3>
          <ul className='grid list-disc gap-2 pl-5 text-sm leading-relaxed'>
            {pricingNotes.map((note) => (
              <li key={note.text}>{note.text}</li>
            ))}
          </ul>
        </section>
      </div>
    </section>
  );
}

export default PricingEveryPlan;
