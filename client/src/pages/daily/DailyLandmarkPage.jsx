import React from 'react';
// Hooks
import useViewerDistanceUnit from '@/hooks/useViewerDistanceUnit';
// Constants
import { DAILY_LANDMARK_PAGE_URL } from '@/utils/constants/routes';
// Data
import { helmetData } from '@/utils/data/helmetData';
import { dailyLandmarkPageAdditionalMeta, dailyLandmarkPageStructuredData } from '@/utils/data/metaData';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import PublicPageLayout from '@/components/common/PublicPageLayout';
import { UNDER_HERO_GAPS } from '@/components/common/PrintsHero';
import DailyHero from '@/components/daily/DailyHero';
import DailyLandmark from '@/components/daily/DailyLandmark';
import DailyHowToPlay from '@/components/daily/DailyHowToPlay';
import DailyWhereFrom from '@/components/daily/DailyWhereFrom';
import DailyCta from '@/components/daily/DailyCta';
// The guides' look for the parts drawn on the page's ground (the landmark's About, How to play,
// where the landmarks come from)
import '@/styles/countryGuide.css';

// The daily landmark (public, pre-rendered and indexed, no sign-up): a game of one landmark model
// a day, its country guessed in six tries. The first render (the one the build saves) has the
// title, the rules, where the landmarks come from (the SEO review of 26 Dec 2026, section 3: the
// page's own words) and the closing card; the day's game fills in once the page runs, as it
// depends on the date and what this browser has kept. Distances are in the unit the viewer chose
// in the map's Settings (km in the first render).
function DailyLandmarkPage() {
  const pageHelmet = helmetData[DAILY_LANDMARK_PAGE_URL];
  const unit = useViewerDistanceUnit();

  return (
    <>
      <HelmetItem
        PageName={pageHelmet.pageName}
        title={pageHelmet.title}
        desc={pageHelmet.desc}
        indexing={pageHelmet.indexing}
        additionalMeta={dailyLandmarkPageAdditionalMeta}
        structuredData={[dailyLandmarkPageStructuredData]}
        canonicalPath={DAILY_LANDMARK_PAGE_URL}
      />

      {/* As wide as Vs mode's page for its top (21 Dec 2026, the user's wish: a hero like Vs
          mode's), the game and the rest under it as wide as before, as far apart as About's parts
          (the same day, the user's wish: "make the gaps match other pages so we are uniform") */}
      <PublicPageLayout width='max-w-[104rem]' mainProps={{ 'aria-labelledby': 'daily-title', 'aria-describedby': 'daily-subtitle' }}>
        <DailyHero headingId='daily-title' linesId='daily-subtitle' />
        <div className={`grid w-full max-w-6xl justify-self-center lg:w-[calc(100%-4rem)] ${UNDER_HERO_GAPS}`} data-daily-content=''>
          <DailyLandmark unit={unit} />
          <DailyHowToPlay unit={unit} />
          <DailyWhereFrom />
          <DailyCta />
        </div>
      </PublicPageLayout>
    </>
  );
}

export default DailyLandmarkPage;
