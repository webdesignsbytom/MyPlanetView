import React from 'react';
// Utils
import { pricingBandPictures } from '@/utils/pricing/pricingPictures';
// Components
import Postmark from '@/components/common/Postmark';
import { HERO_POSTMARK_RIGHT, HeroPrintsRow } from '@/components/common/PageHero';

// Two more (20 Dec 2026, the user's wish: "need 2 more stamps"), each its own tilt: from sm one
// over the left print's top corner and one touching the middle print's foot, between the other
// two's; on a phone, where the middle print is lower, one on the paper left of it (the left
// print's dark night sky swallowed its ink) and one by the right print's foot
// (its wavy lines, 20 Dec 2026, the user's wish, make it half as wide again, its ring the same)
const AIR_MAIL = 'absolute left-[1%] top-[53%] block h-auto w-[16%] -rotate-12 sm:left-[9%] sm:top-0 sm:w-[9%]';
const OFF_WE_GO = 'absolute bottom-[4%] right-[1%] block h-auto w-[28%] rotate-6 sm:bottom-[18%] sm:left-[46%] sm:right-auto sm:w-[13.5%] sm:rotate-[8deg]';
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
 * print's top corner, on its light sky, and (20 Dec 2026, the user's wish) a brown "Air mail" over
 * the left print's top corner and a green "Off we go" with a train under the middle one (above);
 * "See the world" and "Off we go" with wavy lines.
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
          <Postmark id='pricing-postmark-air' top='AIR' bottom='MAIL' className={`postmark-brown ${AIR_MAIL}`} data-pricing-band-postmark='air' />
          <Postmark id='pricing-postmark-go' top='OFF' bottom='WE GO' middle='train' waves className={`postmark-green ${OFF_WE_GO}`} data-pricing-band-postmark='go' />
        </>
      }
    />
  );
}

export default PricingPhotoBand;
