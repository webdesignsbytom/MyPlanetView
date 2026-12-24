import React from 'react';
// Utils
import { countriesHeroPictures } from '@/utils/countries/countriesPictures';
import { countriesHero } from '@/utils/countries/countriesIndexWords';
import { cityStampsFor } from '@/utils/countries/cityStamps';
// Components
import CountryStamp from '@/components/common/CountryStamp';
import Postmark from '@/components/common/Postmark';
import PageHero from '@/components/common/PageHero';

// The three prints tossed down rather than in a row (19 Dec 2026, the user's wish: "dont use this
// shape have them random layout"): each its own size, height and tilt, each overlapping the next
// at a corner. From sm: Giza low on the left, Paharpur smaller and high (a little bigger and
// lower since 20 Dec 2026, the user's wish), Tokyo the biggest
// on the right; on a phone Giza at the top left, Paharpur to its right a little lower,
// Tokyo under them both, its top over both their feet (the same day, the user's wish: "Need to
// make sure the photos overlap slightly": it hung clear of them). Left to right, as PageHero draws
// them (the middle one on top)
const SCATTERED_PRINTS = [
  'left-0 top-[3%] w-[60%] -rotate-[7deg] sm:left-[4%] sm:top-[26%] sm:w-[33%] sm:-rotate-[9deg]',
  'right-[1%] top-[13%] w-[50%] rotate-[6deg] sm:left-[31%] sm:right-auto sm:top-[7%] sm:w-[30%] sm:rotate-[5deg]',
  'left-[9%] top-[45%] w-[58%] -rotate-[3deg] sm:left-[53%] sm:top-[24%] sm:w-[37%] sm:-rotate-[4deg]',
];
// Their box: taller on a phone, where they're stacked more
const SCATTERED_BOX = 'aspect-[8/7] max-w-6xl sm:aspect-[5/2]';

// The stamps, each its own size and tilt, round the prints' edges (the same day, the user's wish:
// "a couple more stamps randomly placed"): "Where next?" over Tokyo's top corner (on a phone
// Paharpur's) and "Air mail" above Giza (on a phone half on Giza and half over its top edge: 20 Dec
// 2026, the user's wish), two postmarks; and two of the map loading screen's country stamps (22 Dec
// 2026, the user's wish: "a combination of these country stamps and the little stamps", in the
// site's name's and "Bon voyage"'s places), each its print's country: Egypt's, green, on Giza's
// foot, and Japan's, red, over Tokyo's foot. "Where next?" red, on its prints, the rest brown:
// partly on the page's ground, the brown turns lighter in dark mode, laid on, where it'd vanish, and
// the country stamps take the cream ink (.stamp-cream-in-dark)
const EGYPT_STAMP = 'absolute bottom-[-3%] left-0 block h-auto w-[27%] sm:bottom-[-2%] sm:left-0 sm:w-[16%]';
// Since 23 Dec 2026 (the user's wish: every page's prints with the daily landmark's mix of stamps)
// from sm higher, on Tokyo's frame and the paper, as over the night street it didn't read; "Air mail"
// blue, so no two postmarks share an ink; and Bangladesh's Dhaka, a rectangle in orange, for
// Paharpur: on a phone on the paper under it, from sm over its top right corner
const NEXT_MARK = 'absolute right-0 top-[8%] block h-auto w-[30%] rotate-[6deg] sm:right-[4%] sm:top-[-7%] sm:w-[21%]';
const DHAKA = { ...cityStampsFor('BD')[0], shape: 'rectangle' };
const BANGLADESH_STAMP = 'absolute right-[2%] top-[57%] block h-auto w-[30%] sm:left-[57%] sm:right-auto sm:top-[1%] sm:w-[13%]';
const AIR_MAIL = 'absolute left-[14%] top-[-5%] block h-auto w-[17%] -rotate-12 sm:left-[16%] sm:top-[3%] sm:w-[9%]';
const JAPAN_STAMP = 'absolute bottom-[-2%] right-0 block h-auto w-[27%] sm:bottom-[-2%] sm:right-[1%] sm:w-[17%]';
// "All aboard" with a train, under Paharpur's print (20 Dec 2026, the user's wish), only where the
// prints are in a row: on a phone, stacked, there's no room under it
const ALL_ABOARD = 'absolute hidden h-auto sm:left-[41%] sm:top-[69%] sm:block sm:w-[9%] sm:-rotate-[8deg]';

/**
 * The country guides' index's top (19 Dec 2026, the user's wish: "match the cool new style"):
 * About's (PageHero), "Countries" as its h1 (`title`, the meta's page name; 'wide', so it fits a
 * phone), Giza, the Paharpur Buddhist Vihara and a taxi in Tokyo at night (20 Dec 2026, the user's wishes, in Big Ben's, Paraty's and Ayutthaya's places) on three prints at their own angles and sizes,
 * scattered (the same day, the user's wishes: "3 images ... all at different angles", then "have
 * them random layout"), and three postmarks and two country stamps round them (above). Its intro (#countries-subtitle) is
 * the page's description.
 */
function CountriesHero({ title }) {
  return (
    <PageHero
      name='countries'
      headingId='countries-title'
      kicker={countriesHero.kicker}
      title={title}
      titleSize='wide'
      tagline={countriesHero.tagline}
      intro={countriesHero.intro}
      introId='countries-subtitle'
      pictures={countriesHeroPictures()}
      printPlaces={SCATTERED_PRINTS}
      printsBox={SCATTERED_BOX}
      postmarks={
        <>
          <CountryStamp id='countries-hero-stamp-eg' code='EG' ink='green' rotate={-6} className={`stamp-cream-in-dark ${EGYPT_STAMP}`} data-countries-stamp='EG' />
          <Postmark id='countries-postmark-next' top='WHERE' bottom='NEXT?' waves className={`postmark-red ${NEXT_MARK}`} data-countries-postmark='next' />
          <Postmark id='countries-postmark-air' top='AIR' bottom='MAIL' className={`postmark-blue ${AIR_MAIL}`} data-countries-postmark='air' />
          <CountryStamp id='countries-hero-stamp-bd' code='BD' stamp={DHAKA} ink='orange' rotate={5} className={`stamp-cream-in-dark ${BANGLADESH_STAMP}`} data-countries-stamp='BD' />
          <CountryStamp id='countries-hero-stamp-jp' code='JP' ink='deep' rotate={8} className={`stamp-cream-in-dark ${JAPAN_STAMP}`} data-countries-stamp='JP' />
          <Postmark id='countries-postmark-train' top='ALL' bottom='ABOARD' middle='train' className={`postmark-brown ${ALL_ABOARD}`} data-countries-postmark='train' />
        </>
      }
    />
  );
}

export default CountriesHero;
