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
import PageTitleCard from '@/components/common/PageTitleCard';
import DailyLandmark from '@/components/daily/DailyLandmark';
import DailyHowToPlay from '@/components/daily/DailyHowToPlay';
import DailyCta from '@/components/daily/DailyCta';

// The daily landmark (public, pre-rendered and indexed, no sign-up): a game of one landmark model
// a day, its country guessed in six tries. The first render (the one the build saves) has the
// title, the rules and the closing card; the day's game fills in once the page runs, as it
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

      <PublicPageLayout mainProps={{ 'aria-labelledby': 'daily-title', 'aria-describedby': 'daily-subtitle' }}>
        <PageTitleCard
          page='Game'
          title='The daily landmark'
          headingId='daily-title'
          subtitle='One landmark a day, drawn as a little 3D model. Guess which country it’s in, in six tries, then share your squares with your friends.'
          subtitleId='daily-subtitle'
          stamp={['New', 'every day']}
        />
        <DailyLandmark unit={unit} />
        <DailyHowToPlay unit={unit} />
        <DailyCta />
      </PublicPageLayout>
    </>
  );
}

export default DailyLandmarkPage;
