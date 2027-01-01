import React from 'react';
// Utils
import { countriesIndexMeta } from '@/utils/countries/countryMeta';
import { travelIndexSchema } from '@/utils/countries/countrySchema';
import { continentsOf } from '@/utils/countries/countryRoutes';
import { CHECKED_MONTH_PAGES } from '@/utils/months/monthPages';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import PublicPageLayout from '@/components/common/PublicPageLayout';
import PaperCard from '@/components/common/PaperCard';
import { UNDER_HERO_WIDTH } from '@/components/common/PrintsHero';
import CountriesHero from '@/components/countries/CountriesHero';
import CountriesGuideContents from '@/components/countries/CountriesGuideContents';
import CountriesMonthKey from '@/components/countries/CountriesMonthKey';
import CountriesQuestions from '@/components/countries/CountriesQuestions';
import ContinentCards from '@/components/countries/ContinentCards';
import CountryFinder from '@/components/countries/CountryFinder';
import CountryStartMap from '@/components/countries/CountryStartMap';
import MonthLinks from '@/components/months/MonthLinks';

/**
 * /travel, the index of the country guides (public, pre-rendered, indexed; /countries, and its h1
 * "Countries", until 26 Dec 2026, the user's wish: "the link in the nav is travel and the hero and
 * url should say that as well"). It exists only when at least one guide is checked; `pages` are
 * the guides this build has (the checked ones; drafts too on the dev server, tagged), A–Z, with a
 * search, the first letter and when to go to find one (CountryFinder), whose finds alone are
 * listed: the page shows the continents' cards instead (ContinentCards, each opening its page,
 * /travel/<continent>; the same day, the user's wish: a visitor loads only the posters of the one
 * or two continents they open, not every guide's).
 * In the site's new look since 19 Dec 2026 (the user's wish: "match the cool new style and
 * probably needs some more text info to help with seo"), as wide as About: About's top
 * (CountriesHero), then, three quarters of its width from lg, what a guide tells you, the finder,
 * the months, how to read them and the guides it finds, the continents' cards, the questions about
 * the guides, and the closing banner back to the map (common/CallToAction's ticket). The words of its own are
 * utils/countries/countriesIndexWords.js.
 */
function CountriesIndexPage({ pages }) {
  const meta = countriesIndexMeta(pages.map((page) => page.name));
  const published = pages.filter((page) => page.status === 'checked').length;

  return (
    <>
      <HelmetItem
        PageName={meta.pageName}
        title={meta.title}
        desc={meta.desc}
        indexing='index,follow'
        structuredData={[travelIndexSchema(continentsOf(pages).map(({ name, path }) => ({ name, path })), meta)]}
        canonicalPath={meta.path}
      />

      <PublicPageLayout width='max-w-[104rem]' mainProps={{ 'aria-labelledby': 'countries-title', 'aria-describedby': 'countries-subtitle' }}>
        <CountriesHero title={meta.pageName} />
        <div className={`grid gap-12 pt-4 lg:pt-8 ${UNDER_HERO_WIDTH}`} data-countries-content=''>
          <CountriesGuideContents />
          {/* The finder and the months on one card, then how to read the months, then the guides
              it finds (3 Dec 2026, the user's wish; one card since 19 Dec 2026) */}
          <CountryFinder
            pages={pages}
            listAll={false}
            months={
              CHECKED_MONTH_PAGES.length ? (
                <MonthLinks look='pill' lead='Where to go in each month: the countries at their best, from these guides.' />
              ) : null
            }
          >
            <CountriesMonthKey />
          </CountryFinder>
          <ContinentCards pages={pages} />
          <CountriesQuestions published={published} months={CHECKED_MONTH_PAGES.length > 0} />
          <CountryStartMap />
        </div>
      </PublicPageLayout>
    </>
  );
}

export default CountriesIndexPage;
