import React from 'react';
// Utils
import { pricingBandPictures } from '@/utils/pricing/pricingPictures';
// The stamps
import { LOADING_STAMPS } from '@/components/common/passportStampArt';
// Components
import CountryStamp from '@/components/common/CountryStamp';
import Postmark from '@/components/common/Postmark';
import { HERO_POSTMARK_RIGHT, HeroPrintsRow } from '@/components/common/PageHero';

// Three of the map loading screen's country stamps, each its print's country (22 Dec 2026, the
// user's wish: "a combination of these country stamps and the little stamps", the first two in "Air
// mail"'s and "Off we go"'s places), each its own tilt: from sm Germany's, for Regensburg, over the
// left print's top corner, Spain's, for Las Médulas, touching the middle print's foot, between the
// postmarks, and Australia's, for K'gari, off the right print's foot; on a phone, where the middle
// print is lower, Germany's on the paper left of it (the left print's dark night sky swallowed the
// ink) and Spain's by the right print's foot, Australia's left out, as there's no room. Half on the
// page, so in the cream ink in dark mode (.stamp-cream-in-dark). Germany's a double rectangle and
// Spain's its hexagon, so the two differ, both bigger on a phone, Germany's a little higher and
// further right (23 Dec 2026, the user's wish)
const GERMANY_STAMP = 'absolute left-[2%] top-[45%] block h-auto w-[27%] sm:left-[6%] sm:top-[-4%] sm:w-[15%]';
const SPAIN_STAMP = 'absolute bottom-[1%] right-0 block h-auto w-[30%] sm:bottom-[13%] sm:left-[43%] sm:right-auto sm:w-[15%]';
const BERLIN = { ...LOADING_STAMPS.find((stamp) => stamp.code === 'DE'), shape: 'rectangle', date: '21 SEP 2019' };
const AUSTRALIA_STAMP = 'absolute hidden h-auto sm:bottom-[5%] sm:right-0 sm:block sm:w-[18%]';
// "See the world" where every hero's left postmark goes (PageHero's HERO_POSTMARK_LEFT), with
// wavy lines running off to its right under the left print's foot (20 Dec 2026, the user's wish:
// "see the world needs wavy lines"), so half as wide again, its ring the same size
const SEE_THE_WORLD = 'absolute bottom-0 left-[2%] block h-auto w-[27%] sm:left-0 sm:w-[18%]';

/**
 * Three photos between the gifts and what every plan includes (20 Dec 2026, the user's wish: "a
 * series of 3 images in the layout the same as" the challenges pages' top): Regensburg's old town
 * at dusk, Las Médulas' orange rocks in the middle and in front, and K'gari's beach, on
 * deckle-edged prints laid out as a page's top lays three (PageHero's HeroPrintsRow), under a brown
 * "See the world" postmark on the left print's corner and a red "Wish you were here" on the right
 * print's top corner, on its light sky, "See the world" with wavy lines, and Germany's, Spain's and
 * Australia's country stamps (above).
 * All public domain (utils/pricing/pricingPictures.js), so no
 * credit line. Only pictures: hidden from screen readers, fetched as they near the screen.
 */
function PricingPhotoBand() {
  return (
    <HeroPrintsRow
      name='pricing-band'
      className='justify-self-center'
      pictures={pricingBandPictures()}
      lazy
      postmarks={
        <>
          <Postmark id='pricing-postmark-world' top='SEE THE' bottom='WORLD' middle='mountains' waves className={`postmark-brown ${SEE_THE_WORLD}`} data-pricing-band-postmark='world' />
          <Postmark id='pricing-postmark-wish' top='WISH YOU' bottom='WERE HERE' waves className={`postmark-red ${HERO_POSTMARK_RIGHT}`} data-pricing-band-postmark='wish' />
          <CountryStamp id='pricing-band-stamp-de' code='DE' stamp={BERLIN} ink='orange' rotate={-10} className={`stamp-cream-in-dark ${GERMANY_STAMP}`} data-pricing-band-stamp='DE' />
          <CountryStamp id='pricing-band-stamp-es' code='ES' ink='green' rotate={8} className={`stamp-cream-in-dark ${SPAIN_STAMP}`} data-pricing-band-stamp='ES' />
          <CountryStamp id='pricing-band-stamp-au' code='AU' ink='deep' rotate={-6} className={`stamp-cream-in-dark ${AUSTRALIA_STAMP}`} data-pricing-band-stamp='AU' />
        </>
      }
    />
  );
}

export default PricingPhotoBand;
