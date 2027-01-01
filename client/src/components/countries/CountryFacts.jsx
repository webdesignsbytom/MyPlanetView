import React from 'react';
// Icons
import { FaCar, FaClock, FaCoins, FaLanguage, FaPhoneAlt, FaPlug, FaPlusCircle } from 'react-icons/fa';
// Constants
import { GUIDE_AUTHOR } from '@/utils/constants/constants';
import { GUIDE_AUTHOR_PAGE_URL } from '@/utils/constants/routes';
// Utils
import { FACT_FIELDS, formatDay } from '@/utils/countries/countryContent';
// Components
import AppAnchor from '@/components/common/AppAnchor';
import AppLink from '@/components/common/AppLink';
import GuideSection from './GuideSection';
import NewTabHint from '@/components/common/NewTabHint';
import useUsDates from '@/hooks/useUsDates';

// The official travel advice linked under the facts, in this order
const ADVICE_SOURCES = [
  { key: 'uk', label: 'UK government (FCDO)' },
  { key: 'ca', label: 'Government of Canada' },
];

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

// A number and its unit kept on one line ("230 V", "50 Hz"): a phone broke "230 V" after the 230
const unitsTogether = (text = '') => text.replace(/(\d) (?=(?:V|Hz)\b)/g, '$1\u00a0');

/**
 * Practical facts (currency, languages, plugs, driving side, time, emergency number,
 * calling code) on a navy card (19 Dec 2026, the guides' new look: the things to check before
 * going), each in a dashed box with its icon in a gold ring, as a list of terms, then their source: Wikidata
 * (CC0), the country's item and the day it was queried; then the official travel advice for it,
 * the UK government's and Canada's (`advice`, `{ uk, ca }`, either may be missing; 20 Dec 2026, the
 * SEO review: scripts/generate-travel-advice.mjs), each opening in a new tab; then who writes and
 * checks the guides (GUIDE_AUTHOR; 21 Dec 2026, the user's wish: moved here from under the title).
 */
function CountryFacts({ name, facts, advice = null }) {
  const us = useUsDates();
  const adviceLinks = ADVICE_SOURCES.filter(({ key }) => advice?.[key]);
  const byKey = Object.fromEntries(facts.items.map((item) => [item.key, item]));

  return (
    <GuideSection id='country-facts-heading' kicker='Before you go' title='Practical facts'>
      <div className='guide-card grid gap-6 px-6 py-7 sm:px-10 sm:py-8 lg:px-8' data-guide-facts=''>
        {/* Each fact in a dashed box of its own: its icon and label, then the fact under them at
            the box's width (20 Dec 2026, the user's wish: on a phone the facts were indented under
            their labels in a narrow column and ran together); two to a row from md, a last one
            alone the row's width */}
        <dl className='grid gap-3 md:grid-cols-2 md:gap-4'>
          {FACT_FIELDS.map(({ key, label }) => {
            const Icon = FACT_ICONS[key] || FaPlusCircle;
            return (
              <div
                key={key}
                className='guide-key-box grid content-start gap-2.5 rounded-xl px-4 py-4 sm:px-5 md:[&:last-child:nth-child(odd)]:col-span-2'
                data-guide-fact={key}
              >
                <dt className='guide-card-gold grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3 text-sm font-semibold uppercase tracking-xl'>
                  <span aria-hidden='true' className='guide-ring grid size-9 place-items-center rounded-full text-sm'>
                    <Icon />
                  </span>
                  {label}
                </dt>
                <dd className='leading-relaxed'>{unitsTogether(byKey[key].text)}</dd>
              </div>
            );
          })}
        </dl>
        <div className='guide-card-rule grid gap-y-2 border-t border-dashed pt-5 text-sm leading-relaxed opacity-85'>
          <p>
            From{' '}
            <AppAnchor href={`https://www.wikidata.org/wiki/${facts.wikidata}`} target='_blank' className='underline underline-offset-2 hover:opacity-80'>
              {name} on Wikidata
              <NewTabHint />
            </AppAnchor>{' '}
            (free to reuse, CC0), queried on {formatDay(facts.queried, { us })}. Rules and numbers change: check before you travel.
          </p>
          {adviceLinks.length ? (
            <p data-guide-advice=''>
              {`Official travel advice for ${name}: `}
              {adviceLinks.map(({ key, label }, i) => (
                <React.Fragment key={key}>
                  {i ? ' and ' : ''}
                  <AppAnchor href={advice[key]} target='_blank' className='underline underline-offset-2 hover:opacity-80'>
                    {label}
                    <NewTabHint />
                  </AppAnchor>
                </React.Fragment>
              ))}
              .
            </p>
          ) : null}
          {/* Who writes and checks the guides (SEO playbook C7), beside what they rest on (21 Dec
              2026, the user's wish: it was under the title), linked to the About page's words on
              them (the SEO review of 26 Dec 2026, section 2.4) */}
          <p data-guide-byline=''>
            Written and checked by <AppLink to={GUIDE_AUTHOR_PAGE_URL} label={GUIDE_AUTHOR} className='font-semibold underline underline-offset-2 hover:opacity-80' />.
          </p>
        </div>
      </div>
    </GuideSection>
  );
}

export default CountryFacts;
