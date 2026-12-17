import React from 'react';
// Icons
import { FiAward, FiBookOpen, FiCalendar, FiCompass, FiImage, FiMap, FiNavigation, FiPrinter, FiShare2 } from 'react-icons/fi';
// Constants
import { COUNTRIES_PAGE_URL, DAILY_LANDMARK_PAGE_URL } from '@/utils/constants/routes';
// Data
import { aboutFeatures } from '@/utils/data/aboutData';
import { HAS_CHECKED_COUNTRY_PAGES } from '@/utils/countries/countryPages';
// Components
import AppLink from '@/components/common/AppLink';
import LinedKicker from '@/components/common/LinedKicker';

const FEATURE_ICONS = {
  map: FiMap,
  photos: FiImage,
  passport: FiBookOpen,
  trips: FiCompass,
  life: FiCalendar,
  collect: FiAward,
  keepsakes: FiPrinter,
  share: FiShare2,
  next: FiNavigation,
};

// The links a card may end with; the guides only once one is published, as there's no page
// before then
const FEATURE_LINKS = {
  guides: HAS_CHECKED_COUNTRY_PAGES ? { to: COUNTRIES_PAGE_URL, label: 'Read the country guides' } : null,
  daily: { to: DAILY_LANDMARK_PAGE_URL, label: 'Play the daily landmark' },
};

/**
 * "What you can keep" (17 Dec 2026, the user's wish: a good amount of words explaining the site,
 * for search engines and people alike): its heading and a line on the paper, then a navy card
 * for each part of the site, its icon in a gold ring, an h3 and a paragraph, two to a row from
 * lg (the last, odd one across the row), and a card's links under its words.
 */
function AboutFeatures() {
  return (
    <section aria-labelledby='about-features-title' className='grid gap-8' data-about-features=''>
      <header className='about-paper grid justify-items-center gap-3 text-center'>
        <LinedKicker size='small'>{aboutFeatures.kicker}</LinedKicker>
        <h2 id='about-features-title' className='max-w-3xl text-3xl font-bold uppercase leading-tight tracking-wide sm:text-4xl'>
          {aboutFeatures.title}
        </h2>
        <p className='about-muted max-w-2xl text-lg leading-relaxed'>{aboutFeatures.intro}</p>
      </header>
      <ul className='grid gap-6 lg:grid-cols-2'>
        {aboutFeatures.items.map(({ id, title, text, links = [] }) => {
          const Icon = FEATURE_ICONS[id];
          const shown = links.map((key) => FEATURE_LINKS[key]).filter(Boolean);
          return (
            <li
              key={id}
              data-about-feature={id}
              className='about-card grid content-start gap-4 p-6 sm:grid-cols-[auto_minmax(0,1fr)] sm:gap-x-5 sm:p-8 lg:last:odd:col-span-2'
            >
              <span aria-hidden='true' className='about-ring grid size-12 place-items-center rounded-full text-xl'>
                {Icon ? <Icon /> : null}
              </span>
              <div className='grid content-start gap-2'>
                <h3 className='text-xl font-bold leading-snug sm:text-2xl'>{title}</h3>
                <p className='leading-relaxed'>{text}</p>
                {shown.length ? (
                  <ul className='grid gap-2 pt-1 sm:grid-flow-col sm:justify-start sm:gap-6' data-about-feature-links=''>
                    {shown.map((link) => (
                      <li key={link.to}>
                        <AppLink to={link.to} label={link.label} />
                      </li>
                    ))}
                  </ul>
                ) : null}
              </div>
            </li>
          );
        })}
      </ul>
    </section>
  );
}

export default AboutFeatures;
