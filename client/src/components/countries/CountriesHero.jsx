import React from 'react';
// Utils
import { countriesHeroPictures } from '@/utils/countries/countriesPictures';
import { countriesHero } from '@/utils/countries/countriesIndexWords';
// Components
import Postmark from '@/components/common/Postmark';
import PageHero from '@/components/common/PageHero';

// The three prints tossed down rather than in a row (19 Dec 2026, the user's wish: "dont use this
// shape have them random layout"): each its own size, height and tilt, each overlapping the next
// at a corner. From sm: Westminster low on the left, Paraty smaller and high, Ayutthaya the biggest
// on the right; on a phone Westminster at the top left, Paraty to its right a little lower,
// Ayutthaya under them both, its top over both their feet (the same day, the user's wish: "Need to
// make sure the photos overlap slightly": it hung clear of them). Left to right, as PageHero draws
// them (the middle one on top)
const SCATTERED_PRINTS = [
  'left-0 top-[3%] w-[60%] -rotate-[7deg] sm:left-[4%] sm:top-[26%] sm:w-[33%] sm:-rotate-[9deg]',
  'right-[1%] top-[13%] w-[50%] rotate-[6deg] sm:left-[32%] sm:right-auto sm:top-[2%] sm:w-[27%] sm:rotate-[5deg]',
  'left-[9%] top-[45%] w-[58%] -rotate-[3deg] sm:left-[53%] sm:top-[24%] sm:w-[37%] sm:-rotate-[4deg]',
];
// Their box: taller on a phone, where they're stacked more
const SCATTERED_BOX = 'aspect-[8/7] max-w-6xl sm:aspect-[5/2]';

// The four postmarks, each its own size and tilt, round the prints' edges (the same day, the
// user's wish: "a couple more stamps randomly placed"): the site's name on Westminster's foot,
// "Where next?" over Ayutthaya's top corner (on a phone Paraty's), "Air mail" above Westminster (on
// a phone by Ayutthaya's top right), "Bon voyage" with its lines to the left over Ayutthaya's foot. Brown but
// "Where next?" (red, on its prints): partly on the page's ground, the brown turns gold in dark
// mode where the red would vanish
const NAME_MARK = 'absolute bottom-0 left-[1%] block h-auto w-[19%] -rotate-6 sm:bottom-[1%] sm:left-[1%] sm:w-[11%]';
const NEXT_MARK = 'absolute right-0 top-[8%] block h-auto w-[30%] rotate-[6deg] sm:right-[4%] sm:top-[13%] sm:w-[21%]';
const AIR_MAIL = 'absolute right-[5%] top-[57%] block h-auto w-[17%] rotate-12 sm:left-[16%] sm:right-auto sm:top-[3%] sm:w-[9%] sm:-rotate-12';
const BON_VOYAGE = 'absolute bottom-[1%] right-[1%] block h-auto w-[30%] rotate-[8deg] sm:bottom-0 sm:right-[2%] sm:w-[19%]';

/**
 * The country guides' index's top (19 Dec 2026, the user's wish: "match the cool new style"):
 * About's (PageHero), "Countries" as its h1 (`title`, the meta's page name; 'wide', so it fits a
 * phone), Westminster, Paraty and Ayutthaya on three prints at their own angles and sizes,
 * scattered (the same day, the user's wishes: "3 images ... all at different angles", then "have
 * them random layout"), and four postmarks round them (above). Its intro (#countries-subtitle) is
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
          <Postmark id='countries-postmark-name' top='MY PLANET' bottom='VIEW' middle='mountains' className={`postmark-brown ${NAME_MARK}`} data-countries-postmark='name' />
          <Postmark id='countries-postmark-next' top='WHERE' bottom='NEXT?' waves className={`postmark-red ${NEXT_MARK}`} data-countries-postmark='next' />
          <Postmark id='countries-postmark-air' top='AIR' bottom='MAIL' className={`postmark-brown ${AIR_MAIL}`} data-countries-postmark='air' />
          <Postmark id='countries-postmark-voyage' top='BON' bottom='VOYAGE' waves='left' className={`postmark-brown ${BON_VOYAGE}`} data-countries-postmark='voyage' />
        </>
      }
    />
  );
}

export default CountriesHero;
