import React from 'react';
// Utils
import { aboutBandPictures } from '@/utils/about/aboutPictures';
// Components
import Postmark from '@/components/common/Postmark';
import { HeroPrintsRow } from '@/components/common/PageHero';

// The three prints tossed down as the country guides' index's (components/countries/
// CountriesHero.jsx), but all one size (20 Dec 2026, the user's wish: "make the 3 images the same
// size"), each its own height and tilt, each overlapping the next at a corner. From sm: the train
// low on the left, the beach high in the middle and on top, the boat on the right; on a phone the
// train at the top left, the beach to its right a little lower, the boat under them both, its top
// over both their feet. Left to right, as HeroPrintsRow draws them (the middle one on top)
const BAND_PRINTS = [
  'left-0 top-[3%] w-[56%] -rotate-[7deg] sm:left-[3%] sm:top-[26%] sm:w-[33%] sm:-rotate-[9deg]',
  'right-[1%] top-[14%] w-[56%] rotate-[6deg] sm:left-[33.5%] sm:right-auto sm:top-[7%] sm:w-[33%] sm:rotate-[5deg]',
  'left-[12%] top-[46%] w-[56%] -rotate-[3deg] sm:left-[63%] sm:top-[22%] sm:w-[33%] sm:-rotate-[4deg]',
];
// Their box: taller on a phone, where they're stacked more (the index's)
const BAND_BOX = 'aspect-[8/7] max-w-6xl sm:aspect-[5/2]';

// The postmarks round the prints' edges, as the index's, each its own size and tilt: the site's
// name green on the train's foot, "All aboard" with a train and its lines to the left above the
// train (on a phone half over its top edge), "Wish you were here" red over the boat's top corner (on
// a phone the beach's), "Bon voyage" with a ship and its lines to the left over the boat's foot, and
// from sm a blue "Air mail" touching the beach's foot. Partly on the page's ground, the brown, green
// and blue turn lighter in dark mode, laid on (styles/prints.css)
const NAME_MARK = 'absolute bottom-0 left-[1%] block h-auto w-[19%] -rotate-6 sm:bottom-[1%] sm:left-0 sm:w-[11%]';
// "All aboard" with wavy lines to its left (20 Dec 2026, the user's wish), so half as wide again,
// reaching further left, its ring where it was
const ABOARD_MARK = 'absolute left-[5.5%] top-[-5%] block h-auto w-[25.5%] -rotate-12 sm:left-[10.5%] sm:top-[3%] sm:w-[13.5%]';
const WISH_MARK = 'absolute right-0 top-[8%] block h-auto w-[30%] rotate-[6deg] sm:right-[2%] sm:top-[10%] sm:w-[21%]';
const VOYAGE_MARK = 'absolute bottom-[1%] right-[1%] block h-auto w-[30%] rotate-[8deg] sm:bottom-0 sm:right-[2%] sm:w-[19%]';
// "Air mail" blue and higher up, touching the beach's foot (20 Dec 2026, the user's wish)
const AIR_MAIL = 'absolute hidden h-auto sm:left-[45%] sm:top-[62%] sm:block sm:w-[9%] sm:-rotate-[8deg]';

/**
 * Three photos under "How it works" (20 Dec 2026, the user's wish: "take the design of the 3 images
 * from the country page. make the 3 images the same size. put it below the how it works section"):
 * a traveller on a train, a couple on a beach at sunset and a family in a boat on a river
 * (utils/about/aboutPictures.js, Pexels', so no credit line), on deckle-edged prints scattered as
 * the guides' index's top, with its postmarks round them (above). Only pictures: hidden from
 * screen readers (HeroPrintsRow), fetched as they near the screen.
 */
function AboutPhotoBand() {
  return (
    <HeroPrintsRow
      name='about-band'
      className='justify-self-center'
      pictures={aboutBandPictures()}
      printPlaces={BAND_PRINTS}
      printsBox={BAND_BOX}
      lazy
      postmarks={
        <>
          <Postmark id='about-band-postmark-name' top='MY PLANET' bottom='VIEW' middle='mountains' className={`postmark-green ${NAME_MARK}`} data-about-band-postmark='name' />
          <Postmark id='about-band-postmark-aboard' top='ALL' bottom='ABOARD' middle='train' waves='left' className={`postmark-brown ${ABOARD_MARK}`} data-about-band-postmark='aboard' />
          <Postmark id='about-band-postmark-wish' top='WISH YOU' bottom='WERE HERE' waves className={`postmark-red ${WISH_MARK}`} data-about-band-postmark='wish' />
          <Postmark id='about-band-postmark-voyage' top='BON' bottom='VOYAGE' middle='ship' waves='left' className={`postmark-brown ${VOYAGE_MARK}`} data-about-band-postmark='voyage' />
          <Postmark id='about-band-postmark-air' top='AIR' bottom='MAIL' className={`postmark-blue ${AIR_MAIL}`} data-about-band-postmark='air' />
        </>
      }
    />
  );
}

export default AboutPhotoBand;
