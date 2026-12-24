import React from 'react';
// Utils
import { homeRowPictures } from '@/utils/home/homeRow';
// Components
import CountryStamp from '@/components/common/CountryStamp';
import Postmark from '@/components/common/Postmark';
import { HERO_POSTMARK_RIGHT, HeroPrintsRow } from '@/components/common/PageHero';

// The stamps in the challenges page's places (components/challenges/ChallengesHero.jsx, copied, so
// either page can move its own), different stamps (24 Dec 2026, the user's wish: "change the stamps
// a little to diffenet ones but same positions"): Chile's in Mongolia's place on the left print's
// foot, for Cuernos del Paine; India's, green, in Turkey's on the Hawa Mahal's top corner; a red
// "Over the horizon" on the right print's top corner; a brown "Far and wide" with a compass under
// the Hawa Mahal ("Off the beaten track" ran past its ring); a small blue "Island hopping" with a ship at Uluru's foot
const CHILE_STAMP = 'absolute left-[37%] top-[33%] block h-auto w-[26%] sm:bottom-[-2%] sm:left-[-1%] sm:top-auto sm:w-[17%]';
const INDIA_STAMP = 'absolute left-0 top-[-5%] block h-auto w-[22%] sm:hidden lg:left-[25%] lg:top-[-9%] lg:block lg:w-[15%]';
const ISLAND_POSTMARK = 'absolute left-[19.4%] top-[67.3%] block h-auto w-[19.2%] rotate-6 sm:hidden lg:left-[57.4%] lg:top-[60.2%] lg:block lg:w-[7.2%] lg:-rotate-[5deg]';
const WIDE_POSTMARK = 'absolute bottom-[-6%] right-[2%] block h-auto w-[22%] -rotate-[4deg] sm:hidden lg:bottom-auto lg:left-[33%] lg:right-auto lg:top-[61%] lg:block lg:w-[11%]';
const HORIZON_POSTMARK = `${HERO_POSTMARK_RIGHT} rotate-[8deg]`;

/**
 * A row of four travel photos between the members' words and the questions (24 Dec 2026, the
 * user's wish: "a row of 4 images just like this from the challenges page"): the home page's own
 * photos (utils/home/homeRow.js; none on another page), laid out as the challenges page's top lays
 * its four (PageHero's HeroPrintsRow), with its stamps' places. Only pictures: hidden from screen
 * readers, fetched as they near the screen.
 */
function HomeTravelRow() {
  return (
    <HeroPrintsRow
      name='home-row'
      className='justify-self-center'
      pictures={homeRowPictures()}
      lazy
      postmarks={
        <>
          <CountryStamp id='home-row-stamp-cl' code='CL' ink='deep' rotate={-10} className={`stamp-cream-in-dark ${CHILE_STAMP}`} data-home-row-stamp='CL' />
          <Postmark id='home-row-postmark-horizon' top='OVER THE' bottom='HORIZON' waves className={`postmark-red ${HORIZON_POSTMARK}`} data-home-row-postmark='horizon' />
          <CountryStamp id='home-row-stamp-in' code='IN' ink='green' rotate={-7} className={`stamp-cream-in-dark ${INDIA_STAMP}`} data-home-row-stamp='IN' />
          <Postmark id='home-row-postmark-wide' top='FAR AND' bottom='WIDE' middle='compass' className={`postmark-brown ${WIDE_POSTMARK}`} data-home-row-postmark='wide' />
          <Postmark id='home-row-postmark-island' top='ISLAND' bottom='HOPPING' middle='ship' className={`postmark-blue ${ISLAND_POSTMARK}`} data-home-row-postmark='island' />
        </>
      }
    />
  );
}

export default HomeTravelRow;
