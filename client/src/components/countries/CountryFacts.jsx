import React from 'react';
// Icons
import { FaCar, FaClock, FaCoins, FaLanguage, FaPhoneAlt, FaPlug, FaPlusCircle } from 'react-icons/fa';
// Utils
import { FACT_FIELDS, formatDay } from '@/utils/countries/countryContent';
// Components
import AppAnchor from '@/components/common/AppAnchor';
import GuideSection from './GuideSection';

// Each fact's icon
const FACT_ICONS = {
  currency: FaCoins,
  languages: FaLanguage,
  plugs: FaPlug,
  driving: FaCar,
  timeZones: FaClock,
  emergency: FaPlusCircle,
  callingCode: FaPhoneAlt,
};

/**
 * Practical facts (currency, languages, plugs, driving side, time, emergency number,
 * calling code) on a navy card (19 Dec 2026, the guides' new look: the things to check before
 * going), each with its icon in a gold ring, as a list of terms, then their source: Wikidata
 * (CC0), the country's item and the day it was queried.
 */
function CountryFacts({ name, facts }) {
  const byKey = Object.fromEntries(facts.items.map((item) => [item.key, item]));

  return (
    <GuideSection id='country-facts-heading' kicker='Before you go' title='Practical facts'>
      <div className='guide-card grid gap-6 px-6 py-7 sm:px-10 sm:py-8 lg:px-8' data-guide-facts=''>
        <dl className='grid gap-x-10 gap-y-6 md:grid-cols-2'>
          {FACT_FIELDS.map(({ key, label }) => {
            const Icon = FACT_ICONS[key] || FaPlusCircle;
            return (
              <div key={key} className='grid content-start gap-1' data-guide-fact={key}>
                <dt className='guide-card-gold grid grid-cols-[auto_minmax(0,1fr)] items-center gap-4 text-sm font-semibold uppercase tracking-xl'>
                  <span aria-hidden='true' className='guide-ring grid size-11 place-items-center rounded-full text-base'>
                    <Icon />
                  </span>
                  {label}
                </dt>
                <dd className='pl-15 leading-relaxed'>{byKey[key].text}</dd>
              </div>
            );
          })}
        </dl>
        <p className='guide-card-rule border-t border-dashed pt-5 text-sm leading-relaxed opacity-85'>
          From{' '}
          <AppAnchor href={`https://www.wikidata.org/wiki/${facts.wikidata}`} target='_blank' className='underline underline-offset-2 hover:opacity-80'>
            {name} on Wikidata
          </AppAnchor>{' '}
          (free to reuse, CC0), queried on {formatDay(facts.queried)}. Rules and numbers change: check before you travel.
        </p>
      </div>
    </GuideSection>
  );
}

export default CountryFacts;
