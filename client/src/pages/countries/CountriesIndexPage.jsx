import React from 'react';
// Utils
import { countriesIndexMeta } from '@/utils/countries/countryMeta';
import { countriesIndexSchema } from '@/utils/countries/countrySchema';
import { countriesBannerPicture } from '@/utils/countries/countriesPictures';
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
import CountryFinder from '@/components/countries/CountryFinder';
import CountryStartMap from '@/components/countries/CountryStartMap';
import MonthLinks from '@/components/months/MonthLinks';

/**
 * /countries, the index of the country guides (public, pre-rendered, indexed). It exists
 * only when at least one guide is checked; `pages` are the guides this build has (the
 * checked ones; drafts too on the dev server, tagged), A–Z, with a search, the first letter and
 * when to go to find one (CountryFinder).
 * In the site's new look since 19 Dec 2026 (the user's wish: "match the cool new style and
 * probably needs some more text info to help with seo"), as wide as About: About's top
 * (CountriesHero), then, three quarters of its width from lg, what a guide tells you, the finder,
 * the months, how to read them, the guides by continent, the questions about the guides, and the
 * closing card with a photo. The words of its own are utils/countries/countriesIndexWords.js.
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
        structuredData={[countriesIndexSchema(pages, meta)]}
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
            months={
              CHECKED_MONTH_PAGES.length ? (
                <MonthLinks look='pill' lead='Where to go in each month: the countries at their best, from these guides.' />
              ) : null
            }
          >
            <CountriesMonthKey />
          </CountryFinder>
          <CountriesQuestions published={published} months={CHECKED_MONTH_PAGES.length > 0} />
          <CountryStartMap picture={countriesBannerPicture()} />
        </div>
      </PublicPageLayout>
    </>
  );
}

export default CountriesIndexPage;
