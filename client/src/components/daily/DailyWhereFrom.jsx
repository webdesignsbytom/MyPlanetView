import React from 'react';
// Constants
import { COUNTRIES_PAGE_URL, countryPagePath } from '@/utils/constants/routes';
// Utils
import { COUNTRY_PAGES } from '@/utils/countries/countryPages';
import { dailyLandmarksWords } from '@/utils/daily/dailyPageWords';
import { countryName } from '@/utils/map/countries';
// Components
import AppLink from '@/components/common/AppLink';
import GuideSection from '@/components/countries/GuideSection';

const LINK = 'underline underline-offset-2 hover:opacity-80';

// The published guides, by name (the dev server's drafts are never linked)
const GUIDES = COUNTRY_PAGES.filter((page) => page.status === 'checked')
  .map((page) => ({ slug: page.slug, name: countryName(page.code) }))
  .sort((a, b) => a.name.localeCompare(b.name, 'en'));

/**
 * What the landmarks are and where they come from, then the country guides to read up in (the SEO
 * review of 26 Dec 2026, section 3: the page's own words, as the game itself draws in the browser).
 * Drawn as "How to play" is, on the page's ground, and all in the first render, which the build
 * saves (utils/daily/dailyPageWords.js has the words).
 */
function DailyWhereFrom() {
  const words = dailyLandmarksWords;
  return (
    <GuideSection id='daily-landmarks-title' kicker={words.kicker} title={words.title} columns data-daily-landmarks=''>
      {words.paragraphs.map((paragraph) => (
        <p key={paragraph} className='max-w-prose text-lg leading-relaxed'>
          {paragraph}
        </p>
      ))}
      {GUIDES.length ? (
        <div className='grid gap-3' data-daily-guides=''>
          <p className='max-w-prose text-lg leading-relaxed'>{words.guides}</p>
          <ul className='grid grid-cols-2 gap-x-6 gap-y-1.5 text-lg sm:grid-cols-3'>
            {GUIDES.map((guide) => (
              <li key={guide.slug}>
                <AppLink to={countryPagePath(guide.slug)} label={guide.name} className={LINK} />
              </li>
            ))}
          </ul>
          <p className='text-lg'>
            <AppLink to={COUNTRIES_PAGE_URL} label={words.allGuides} className={`font-semibold ${LINK}`} />
          </p>
        </div>
      ) : null}
    </GuideSection>
  );
}

export default DailyWhereFrom;
