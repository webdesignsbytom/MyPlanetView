import React from 'react';
// Constants
import { HOME_PAGE_URL } from '@/utils/constants/routes';
// Data
import { helmetData } from '@/utils/data/helmetData';
import {
  homePageAdditionalMeta,
  homePageStructuredData,
  websiteStructuredData,
} from '@/utils/data/metaData';
// Components
import { HelmetItem } from '@/components/utils/HelmetItem';
import HomeView from '@/components/home/HomeView';

// The home page (29 Nov 2026, the user's wish: the draft at /dev/home with its picture 19 made
// the real one): its own bar, the travel collage behind the title, and the turning globe
// (HomeView); since 21 Dec 2026 (the user's wish: "made for perfect seo", showing off the
// features) what the site is, its features with pictures of the site, the plans, a few questions
// and the footer under it (HomeSections). Why it exists and who runs it are on the About page.
const HomePage = React.memo(() => {
  const pageHelmet = helmetData[HOME_PAGE_URL];

  return (
    <>
      {/* Tab Data */}
      <HelmetItem
        PageName={pageHelmet.pageName}
        title={pageHelmet.title}
        desc={pageHelmet.desc}
        indexing={pageHelmet.indexing}
        additionalMeta={homePageAdditionalMeta}
        structuredData={[homePageStructuredData, websiteStructuredData]}
        canonicalPath={HOME_PAGE_URL}
      />
      <HomeView />
    </>
  );
});

export default HomePage;
