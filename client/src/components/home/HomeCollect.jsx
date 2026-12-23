import React from 'react';
// Constants
import { DAILY_LANDMARK_PAGE_URL } from '@/utils/constants/routes';
// Data
import { homeCollect } from '@/utils/data/homeData';
// Components
import HomeHeading from './HomeHeading';
import { HomeTextLink } from './HomeFeature';
import { HomePrint } from './HomeShots';

// Each print's tilt along the gallery, one way then the other
const TILTS = ['-rotate-2', 'rotate-1', '-rotate-1', 'rotate-2', '-rotate-1', 'rotate-1'];

/**
 * Collecting the world (21 Dec 2026, the user's plan: "the fun parts on top": the passport, the
 * landmarks with their 3D models, airport stamps, stats, badges and the map styles): its heading and
 * words in the middle of the page, then a gallery of pictures of the site, each on a print with its
 * caption, three to a row from lg, two from sm; then the daily landmark game.
 */
function HomeCollect() {
  return (
    <section aria-labelledby='home-collect-heading' data-home-feature={homeCollect.id} className='grid justify-items-center gap-12'>
      <div className='ground-inset grid max-w-3xl justify-items-center gap-5 text-center'>
        <HomeHeading id='home-collect-heading' kicker={homeCollect.kicker} title={homeCollect.title} centred />
        {homeCollect.paragraphs.map((paragraph) => (
          <p key={paragraph} className='text-lg leading-relaxed'>
            {paragraph}
          </p>
        ))}
      </div>
      <ul className='grid w-full gap-x-10 gap-y-12 px-2 sm:grid-cols-2 sm:px-0 lg:grid-cols-3' data-home-gallery=''>
        {homeCollect.shots.map((shot, index) => (
          <li key={shot.key} className='grid'>
            <HomePrint shot={shot} size='small' tilt={TILTS[index % TILTS.length]} />
          </li>
        ))}
      </ul>
      <HomeTextLink to={DAILY_LANDMARK_PAGE_URL} className='text-center'>{homeCollect.dailyLink}</HomeTextLink>
    </section>
  );
}

export default HomeCollect;
