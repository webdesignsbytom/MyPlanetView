import React from 'react';
// Constants
import { ABOUT_PAGE_URL } from '@/utils/constants/routes';
// Data
import { helmetData } from '@/utils/data/helmetData';
import { aboutPageAdditionalMeta, aboutPageStructuredData, guideAuthorStructuredData } from '@/utils/data/metaData';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import PublicPageLayout from '@/components/common/PublicPageLayout';
import { UNDER_HERO_GAPS, UNDER_HERO_WIDTH } from '@/components/common/PrintsHero';
import AboutHero from '@/components/about/AboutHero';
import AboutStory from '@/components/about/AboutStory';
import AboutFeatures from '@/components/about/AboutFeatures';
import AboutGroups from '@/components/about/AboutGroups';
import AboutPlansBanner from '@/components/about/AboutPlansBanner';
import AboutSteps from '@/components/about/AboutSteps';
import AboutPhotoBand from '@/components/about/AboutPhotoBand';
import AboutPrivacy from '@/components/about/AboutPrivacy';
import AboutWhoRuns from '@/components/about/AboutWhoRuns';
import AboutCta from '@/components/about/AboutCta';
// Styles: the page's own, on the cream paper
import '@/styles/about.css';

/**
 * The About page (17 Dec 2026, the user's design and wish: "i need the about page improved ... we
 * need a good amount of text explaining the site for seo"): on the bucket list's and FAQ's cream
 * paper and as wide as their pages, its top across the whole width, then, three quarters of it
 * from lg (UNDER_HERO_WIDTH): the story, what you can keep, who it is for, a banner to the plans
 * (19 Dec 2026, the user's wish), how it works (#how-it-works), privacy, who runs it, and a way
 * to start. Every word is in the first render,
 * so the pre-rendered page has it all (utils/data/aboutData.js).
 */
function AboutPage() {
  const pageHelmet = helmetData[ABOUT_PAGE_URL];

  return (
    <>
      <HelmetItem
        PageName={pageHelmet.pageName}
        desc={pageHelmet.desc}
        indexing={pageHelmet.indexing}
        additionalMeta={aboutPageAdditionalMeta}
        structuredData={[aboutPageStructuredData, guideAuthorStructuredData]}
        canonicalPath={ABOUT_PAGE_URL}
      />

      <PublicPageLayout ground='paper' width='max-w-[104rem]' mainProps={{ 'aria-labelledby': 'about-title', 'aria-describedby': 'about-subtitle' }}>
        <AboutHero />
        <div className={`grid ${UNDER_HERO_GAPS} ${UNDER_HERO_WIDTH}`} data-about-content=''>
          <AboutStory />
          <AboutFeatures />
          <AboutGroups />
          <AboutPlansBanner />
          <AboutSteps />
          <AboutPhotoBand />
          <AboutPrivacy />
          <AboutWhoRuns />
          <AboutCta />
        </div>
      </PublicPageLayout>
    </>
  );
}

export default AboutPage;
