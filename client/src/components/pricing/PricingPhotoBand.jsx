import React from 'react';
// Utils
import { pricingBandPictures } from '@/utils/pricing/pricingPictures';
// Components
import Postmark from '@/components/common/Postmark';
import { HERO_POSTMARK_LEFT, HERO_POSTMARK_RIGHT, HeroPrintsRow } from '@/components/common/PageHero';

/**
 * Three photos between the gifts and what every plan includes (20 Dec 2026, the user's wish: "a
 * series of 3 images in the layout the same as" the challenges pages' top): Regensburg's old town
 * at dusk, Las Médulas' orange rocks in the middle and in front, and K'gari's beach, on
 * deckle-edged prints laid out as a page's top lays three (PageHero's HeroPrintsRow), under a brown
 * "See the world" postmark on the left print's corner and a red "Wish you were here" on the right
 * print's top corner, on its light sky. All public domain (utils/pricing/pricingPictures.js), so no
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
          <Postmark id='pricing-postmark-world' top='SEE THE' bottom='WORLD' middle='mountains' className={`postmark-brown ${HERO_POSTMARK_LEFT}`} data-pricing-band-postmark='world' />
          <Postmark id='pricing-postmark-wish' top='WISH YOU' bottom='WERE HERE' waves className={`postmark-red ${HERO_POSTMARK_RIGHT}`} data-pricing-band-postmark='wish' />
        </>
      }
    />
  );
}

export default PricingPhotoBand;
