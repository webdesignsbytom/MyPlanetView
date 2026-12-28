import React from 'react';
// Utils
import { countryPageMeta, nameInSentence } from '@/utils/countries/countryMeta';
import { countryPageSchema, guideDates } from '@/utils/countries/countrySchema';
import { countrySharePicture, countrySharePictureAlt } from '@/utils/seo/sharePictures';
import { hasPoster } from '@/utils/map/posterData';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import PublicPageLayout from '@/components/common/PublicPageLayout';
import { UNDER_HERO_WIDTH } from '@/components/common/PrintsHero';
import CountryPageHeader from '@/components/countries/CountryPageHeader';
import GuideSection, { GuideDivider } from '@/components/countries/GuideSection';
import CountryStamp from '@/components/countries/CountryStamp';
import CountryWhenToGo from '@/components/countries/CountryWhenToGo';
import CountryCulture from '@/components/countries/CountryCulture';
import CountryLandmarks from '@/components/countries/CountryLandmarks';
import CountryFacts from '@/components/countries/CountryFacts';
import CountryStartMap from '@/components/countries/CountryStartMap';
import CountryTravelOffers from '@/components/countries/CountryTravelOffers';
// Styles: the guides' own, on the page's ground
import '@/styles/countryGuide.css';

/**
 * A country guide, /travel/<continent>/<slug> (/countries/<slug> until 26 Dec 2026; public, pre-rendered, indexed once checked). In the site's
 * new look since 19 Dec 2026 (the user's wish: "a full on glow up ... a cross between the about
 * page and bucket list page. with cool stylings on important things. but lots of text just laid
 * out on the page"), as wide as About: the bucket list's top (CountryPageHeader: the name, the
 * summary, the best months, the poster and the best-known landmark's photo as prints), then, three
 * quarters of its width from lg, its words straight on the page's ground: the overview, when to go
 * (the months on a card), culture and customs (what to eat on a card, as a menu), the landmarks
 * as prints, the practical facts on a card, travel offers on a navy banner (the Travel Desk and
 * two partner cards, for every visitor) and a way to start a map. `page` is the content file with
 * the country's name and landmarks (lazyPages.js loads it with this code, so the first render is
 * whole). Drafts exist only on the dev server, and are never indexed. A gold compass star parts
 * each of the guide's parts from the next (GuideDivider; 19 Dec 2026, the user's report: they ran
 * together), but none under the phrases' table, before the landmarks (the same day, the user's
 * wish: "get rid of this underline with a star below the phrases table"), and the country's stamp
 * fills the room under the Overview heading.
 */
function CountryPage({ page }) {
  const meta = countryPageMeta(page, page.name);
  const named = nameInSentence(page.name);
  const isDraft = page.status !== 'checked';
  // A published guide is shared as an article, dated the day it was last checked (the SEO review
  // of 26 Dec 2026, section 2.3; its structured data says the same)
  const dates = isDraft ? null : guideDates(page);
  const articleMeta = dates
    ? [
        { property: 'og:type', content: 'article' },
        { property: 'article:published_time', content: dates.published },
        { property: 'article:modified_time', content: dates.modified },
      ]
    : [];

  return (
    <>
      <HelmetItem
        PageName={meta.pageName}
        title={meta.title}
        desc={meta.desc}
        indexing={isDraft ? 'noindex,nofollow' : 'index,follow'}
        ogImage={isDraft ? undefined : countrySharePicture(page.slug, hasPoster(page.code))}
        ogImageAlt={isDraft ? undefined : countrySharePictureAlt(page.name, hasPoster(page.code))}
        additionalMeta={articleMeta}
        structuredData={[countryPageSchema(page, meta)]}
        canonicalPath={meta.path}
      />

      <PublicPageLayout width='max-w-[104rem]' mainProps={{ 'aria-labelledby': 'country-title', 'aria-describedby': 'country-summary' }}>
        <CountryPageHeader page={page} />

        <div className={`grid gap-12 pt-6 sm:gap-14 lg:pt-10 ${UNDER_HERO_WIDTH}`} data-guide-content=''>
          <GuideSection id='country-overview-heading' kicker={`Welcome to ${named}`} title='Overview' columns aside={<CountryStamp code={page.code} lines={page.stamp} />} data-guide-overview=''>
            {page.overview.map((paragraph, index) => (
              <p key={paragraph} className={`max-w-prose text-lg leading-relaxed ${index ? '' : 'guide-dropcap'}`}>
                {paragraph}
              </p>
            ))}
          </GuideSection>

          <GuideDivider />
          <CountryWhenToGo name={page.name} named={named} whenToGo={page.whenToGo} />
          <GuideDivider />
          <CountryCulture culture={page.culture} named={named} />
          <CountryLandmarks named={named} landmarks={page.landmarks} />
          <GuideDivider />
          <CountryFacts name={page.name} facts={page.facts} advice={page.travelAdvice} />

          <CountryTravelOffers
            guide={{ code: page.code, name: page.name, slug: page.slug, months: page.whenToGo.months }}
            named={named}
          />

          <CountryStartMap named={named} />
        </div>
      </PublicPageLayout>
    </>
  );
}

export default CountryPage;
