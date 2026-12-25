import React from 'react';
// Utils
import { MONTH_LABELS } from '@/utils/months/monthContent';
import { MONTH_PAGES } from '@/utils/months/monthPages';
import { monthPageMeta } from '@/utils/months/monthMeta';
import { monthPageSchema } from '@/utils/months/monthSchema';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import { monthSharePicture, monthSharePictureAlt } from '@/utils/seo/sharePictures';
import PublicPageLayout from '@/components/common/PublicPageLayout';
import Postmark from '@/components/common/Postmark';
import { UNDER_HERO_WIDTH } from '@/components/common/PrintsHero';
import GuideSection, { GuideDivider } from '@/components/countries/GuideSection';
import CountryStartMap from '@/components/countries/CountryStartMap';
import MonthPageHeader from '@/components/months/MonthPageHeader';
import MonthBestList from '@/components/months/MonthBestList';
import MonthMoreList from '@/components/months/MonthMoreList';
import MonthNav from '@/components/months/MonthNav';
// Styles
import '@/styles/countryGuide.css';
import '@/styles/prints.css';

/**
 * "Where to go in <month>", /where-to-go/<month> (public, pre-rendered, indexed once
 * checked). In the country guides' look since 21 Dec 2026 (the user's wish: "these pages need a
 * hero like on the faq page, ... all the containers need a glow up to match the styles on other
 * pages"), as wide as a guide: the FAQ's top (MonthPageHeader: the month's summary and its
 * countries in brief, with prints of its festivals and landmarks), then, three quarters of its
 * width from lg, the month's own introduction straight on the page's ground with a red postmark
 * of the month beside its heading, then from the country guides the countries at their best as
 * tickets (poster, the season then, its festivals), those also good and the regions at their best
 * where the rest of their country isn't as slim tickets with their flags, each linking to its
 * guide, a gold compass star between each part; then the other months on a ticket and a way to
 * start a map. `page` is the month file with its `picks` (scripts/month-pages.mjs; lazyPages.js
 * loads it with this code, so the first render is whole). Drafts exist only on the dev server,
 * and are never indexed.
 */
function MonthPage({ page }) {
  const label = MONTH_LABELS[page.month - 1];
  const meta = monthPageMeta(page, {
    bestNames: page.picks.best.map((pick) => pick.name),
    goodNames: page.picks.good.map((pick) => pick.name),
  });
  const isDraft = page.status !== 'checked';
  // The section links its own months; drafts only show beside drafts (development)
  const months = MONTH_PAGES.filter((month) => month.status === 'checked' || isDraft);
  const { best, good, regions } = page.picks;

  return (
    <>
      <HelmetItem
        PageName={meta.pageName}
        title={meta.title}
        desc={meta.desc}
        indexing={isDraft ? 'noindex,nofollow' : 'index,follow'}
        ogImage={isDraft ? undefined : monthSharePicture(page.slug)}
        ogImageAlt={isDraft ? undefined : monthSharePictureAlt(label)}
        structuredData={[monthPageSchema(page, meta)]}
        canonicalPath={meta.path}
      />

      <PublicPageLayout width='max-w-[104rem]' mainProps={{ 'aria-labelledby': 'month-title', 'aria-describedby': 'month-summary' }}>
        <MonthPageHeader page={page} />

        <div className={`grid gap-12 pt-6 sm:gap-14 lg:pt-10 ${UNDER_HERO_WIDTH}`} data-month-content=''>
          <GuideSection
            id='month-intro-heading'
            kicker='Before you book'
            title={`${label} around the world`}
            columns
            aside={
              <Postmark
                id='month-postmark-world'
                top={label.toUpperCase()}
                bottom='WORLDWIDE'
                middle='globe'
                className='guide-stamp-ink block h-auto w-28 rotate-6 sm:w-36 lg:w-44'
                aria-hidden='true'
                data-month-postmark='world'
              />
            }
            data-month-intro=''
          >
            {page.intro.map((paragraph, index) => (
              <p key={paragraph} className={`max-w-prose text-lg leading-relaxed ${index ? '' : 'guide-dropcap'}`}>
                {paragraph}
              </p>
            ))}
          </GuideSection>

          {best.length ? (
            <>
              <GuideDivider />
              <MonthBestList label={label} picks={best} />
            </>
          ) : null}
          {good.length ? (
            <>
              <GuideDivider />
              <MonthMoreList kicker='Worth the trip too' title={`Also good in ${label}`} titleId='month-good-heading' picks={good} kind='good' />
            </>
          ) : null}
          {regions.length ? (
            <>
              <GuideDivider />
              <MonthMoreList
                kicker='Region by region'
                title={`Regions at their best in ${label}`}
                titleId='month-regions-heading'
                picks={regions}
                kind='regions'
              />
            </>
          ) : null}

          {months.length > 1 ? <MonthNav months={months} current={page.month} /> : null}
          <CountryStartMap />
        </div>
      </PublicPageLayout>
    </>
  );
}

export default MonthPage;
