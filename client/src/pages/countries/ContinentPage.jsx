import React from 'react';
// Utils
import { continentPageMeta } from '@/utils/countries/countryMeta';
import { countriesIndexSchema } from '@/utils/countries/countrySchema';
import { continentListTitle } from '@/utils/countries/countriesIndexWords';
import { continentIntro, continentIntroTitle } from '@/utils/countries/continentIntros';
import { COUNTRIES_SECTION } from '@/utils/countries/countryRoutes';
import { CHECKED_MONTH_PAGES } from '@/utils/months/monthPages';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import Breadcrumbs from '@/components/common/Breadcrumbs';
import PublicPageLayout from '@/components/common/PublicPageLayout';
import { UNDER_HERO_WIDTH } from '@/components/common/PrintsHero';
import ContinentHero from '@/components/countries/ContinentHero';
import GuideSection, { GuideDivider } from '@/components/countries/GuideSection';
import CountriesMonthKey from '@/components/countries/CountriesMonthKey';
import CountryFinder from '@/components/countries/CountryFinder';
import CountryStartMap from '@/components/countries/CountryStartMap';
import MonthLinks from '@/components/months/MonthLinks';
// Styles: the guides' own (the introduction's drop cap and muted kicker)
import '@/styles/countryGuide.css';

/**
 * /travel/<continent>, a continent's guides (public, pre-rendered, indexed; 26 Dec 2026, the
 * user's wish: /travel shows the continents, each opening a page of its own, so a visitor loads
 * only the posters of the continents they open). `pages` are this continent's rows of the index
 * (this build's guides, A–Z). The trail back to /travel over its top (ContinentHero: its name, its
 * shape drawn large), then, as wide as /travel's, the continent's own introduction
 * (utils/countries/continentIntros.js; 2 Jan 2027, the user's wish after the SEO check) straight on
 * the page's ground as a guide's parts are, a gold compass star, the finder (its search, first letter and month
 * narrowing this continent's guides, all shown until one is set) with the month pages' links, how
 * to read the months, the guides' cards, and the closing banner back to the map.
 */
function ContinentPage({ pages }) {
  const { continent: name, continentSlug: slug } = pages[0];
  const meta = continentPageMeta(
    name,
    slug,
    pages.map((page) => page.name),
  );
  const intro = continentIntro(slug);

  return (
    <>
      <HelmetItem
        PageName={meta.pageName}
        title={meta.title}
        desc={meta.desc}
        indexing='index,follow'
        structuredData={[countriesIndexSchema(pages, meta)]}
        canonicalPath={meta.path}
      />

      <PublicPageLayout width='max-w-[104rem]' mainProps={{ 'aria-labelledby': 'continent-title', 'aria-describedby': 'continent-subtitle' }}>
        <div className='grid gap-6' data-continent-page={slug}>
          <div className='ground-inset text-ground-ink'>
            <Breadcrumbs items={[COUNTRIES_SECTION, { name, href: meta.path }]} className='w-full' />
          </div>
          <ContinentHero continent={slug} name={name} count={pages.length} />
        </div>
        <div className={`grid gap-12 pt-4 lg:pt-8 ${UNDER_HERO_WIDTH}`} data-continent-content=''>
          {intro.length ? (
            <>
              <GuideSection id='continent-intro-heading' kicker='Before you book' title={continentIntroTitle(name)} gap='gap-6' data-continent-intro={slug}>
                <div className='ground-inset grid gap-5'>
                  {intro.map((paragraph, index) => (
                    <p key={paragraph} className={`max-w-prose text-lg leading-relaxed ${index ? '' : 'guide-dropcap'}`}>
                      {paragraph}
                    </p>
                  ))}
                </div>
              </GuideSection>
              <GuideDivider />
            </>
          ) : null}
          <CountryFinder
            pages={pages}
            listTitle={continentListTitle}
            months={
              CHECKED_MONTH_PAGES.length ? (
                <MonthLinks look='pill' lead='Where to go in each month: the countries at their best, from these guides.' />
              ) : null
            }
          >
            <CountriesMonthKey />
          </CountryFinder>
          <CountryStartMap />
        </div>
      </PublicPageLayout>
    </>
  );
}

export default ContinentPage;
