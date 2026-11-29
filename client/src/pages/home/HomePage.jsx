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
// (HomeView). How it works, who it's for and the privacy promise are on the About page.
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
