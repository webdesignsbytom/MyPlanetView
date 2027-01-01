import React from 'react';
// Constants
import { TRAVEL_PAGE_URL } from '@/utils/constants/routes';
// Data
import { homeFeatures, homeKeepsakes } from '@/utils/data/homeData';
// Utils
import { HAS_CHECKED_COUNTRY_PAGES } from '@/utils/countries/countryPages';
// Components
import { UNDER_HERO_WIDTH } from '@/components/common/PrintsHero';
import HomeIntroduction from './HomeIntroduction';
import HomeAudience from './HomeAudience';
import HomeFeature, { HomeTextLink } from './HomeFeature';
import HomeCollect from './HomeCollect';
import HomePlans from './HomePlans';
import HomeQuotes from './HomeQuotes';
import HomeTravelRow from './HomeTravelRow';
import HomeQuestions from './HomeQuestions';
import { HomeCta, HomeFree } from './HomeBanners';

const feature = (id) => homeFeatures.find((item) => item.id === id);

/**
 * Everything under the home page's hero (21 Dec 2026, the user's plan: docs/business/SELLING-POINTS.md
 * "The home page"), on the site's own ground, as the other pages: the cream paper with navy cards in
 * light mode, the navy with cream cards in dark (styles/index.css atlas-page). What the site is,
 * who it's for (just you, the two of you or your family; 1 Jan 2027), then the photo album and sharing it privately, the free map, planning and the moments you only
 * get once, collecting the world, keepsakes, the plans, members' quotes (only real ones), a few
 * questions and the way to start. Pictures of the site beside each feature. As wide as the public
 * pages' content under their tops (common/PrintsHero UNDER_HERO_WIDTH): all the page's width but
 * 2rem a side from lg to xl, the home page's first (25 Dec 2026, the user's wish), then three
 * quarters of it. Every
 * word is in the first render, so the pre-rendered page has it all (utils/data/homeData.js).
 */
function HomeSections() {
  return (
    <div className='atlas-page atlas-paperwork grid' data-home-sections=''>
      <div className='mx-auto grid w-full max-w-[104rem] px-4 pb-16 pt-14 sm:px-8 sm:pb-24 sm:pt-20'>
        <div className={`grid gap-20 sm:gap-24 lg:gap-28 ${UNDER_HERO_WIDTH}`} data-home-width=''>
          <HomeIntroduction />
          <HomeAudience />
          <HomeFeature feature={feature('album')} />
          <HomeFeature feature={feature('share')} flip />
          <HomeFree />
          <HomeFeature feature={feature('plan')}>
            {HAS_CHECKED_COUNTRY_PAGES ? <HomeTextLink to={TRAVEL_PAGE_URL} className='justify-self-center text-center sm:justify-self-start sm:text-left'>{feature('plan').guidesLink}</HomeTextLink> : null}
          </HomeFeature>
          <HomeFeature feature={feature('moments')} flip />
          <HomeCollect />
          <HomeFeature feature={homeKeepsakes} />
          <HomePlans />
          {/* Four travel photos between the members' words and the questions, half the sections' gap
              either side (24 Dec 2026, the user's wishes) */}
          <div className='grid w-full gap-10 sm:gap-12 lg:gap-14' data-home-row-band=''>
            <HomeQuotes />
            <HomeTravelRow />
            <HomeQuestions />
          </div>
          <HomeCta />
        </div>
      </div>
    </div>
  );
}

export default HomeSections;
