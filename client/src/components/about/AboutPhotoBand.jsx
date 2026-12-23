import React from 'react';
// Utils
import { aboutBandPictures } from '@/utils/about/aboutPictures';
// Components
import CountryStamp from '@/components/common/CountryStamp';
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

// The stamps round the prints' edges, as the index's, each its own size and tilt: three postmarks,
// "All aboard" with a train and its lines to the left above the train (on a phone half over its top
// edge), "Wish you were here" red over the boat's top corner (on a phone the beach's) and "Bon
// voyage" with a ship and its lines to the left over the boat's foot; and two of the map loading
// screen's country stamps (22 Dec 2026, the user's wish: "a combination of these country stamps and
// the little stamps", in the site's name's and "Air mail"'s places), each for what its print shows:
// Switzerland's, the land of mountain trains, green on the train's foot, and from sm the Maldives',
// orange, touching the beach's foot. Partly on the page's ground, the postmarks' brown turns lighter
// in dark mode, laid on (styles/prints.css), and the country stamps take the cream ink
// (.stamp-cream-in-dark)
const SWISS_STAMP = 'absolute bottom-[-3%] left-0 block h-auto w-[27%] sm:bottom-[-2%] sm:left-[-1%] sm:w-[16%]';
// "All aboard" with wavy lines to its left (20 Dec 2026, the user's wish), so half as wide again,
// reaching further left, its ring where it was
const ABOARD_MARK = 'absolute left-[5.5%] top-[-5%] block h-auto w-[25.5%] -rotate-12 sm:left-[10.5%] sm:top-[3%] sm:w-[13.5%]';
const WISH_MARK = 'absolute right-0 top-[8%] block h-auto w-[30%] rotate-[6deg] sm:right-[2%] sm:top-[10%] sm:w-[21%]';
// Blue since 23 Dec 2026, so the band's five stamps are five inks, not two browns
const VOYAGE_MARK = 'absolute bottom-[1%] right-[1%] block h-auto w-[30%] rotate-[8deg] sm:bottom-0 sm:right-[2%] sm:w-[19%]';
// The Maldives' stamp where "Air mail" was, touching the beach's foot (20 Dec 2026, the user's wish);
// on a phone too since 23 Dec 2026, on the paper between the beach's foot and "Bon voyage", so each
// size has two city stamps of different shapes among its postmarks, as the daily landmark's top
const MALDIVES_STAMP = 'absolute right-[4%] top-[57%] block h-auto w-[26%] sm:left-[42%] sm:right-auto sm:top-[59%] sm:w-[16%]';

/**
 * Three photos under "How it works" (20 Dec 2026, the user's wish: "take the design of the 3 images
 * from the country page. make the 3 images the same size. put it below the how it works section"):
 * a traveller on a train, a couple on a beach at sunset and a family in a boat on a river
 * (utils/about/aboutPictures.js, Pexels', so no credit line), on deckle-edged prints scattered as
 * the guides' index's top, with its postmarks and country stamps round them (above). Only pictures: hidden from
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
          <CountryStamp id='about-band-stamp-ch' code='CH' ink='green' rotate={-6} className={`stamp-cream-in-dark ${SWISS_STAMP}`} data-about-band-stamp='CH' />
          <Postmark id='about-band-postmark-aboard' top='ALL' bottom='ABOARD' middle='train' waves='left' className={`postmark-brown ${ABOARD_MARK}`} data-about-band-postmark='aboard' />
          <Postmark id='about-band-postmark-wish' top='WISH YOU' bottom='WERE HERE' waves className={`postmark-red ${WISH_MARK}`} data-about-band-postmark='wish' />
          <Postmark id='about-band-postmark-voyage' top='BON' bottom='VOYAGE' middle='ship' waves='left' className={`postmark-blue ${VOYAGE_MARK}`} data-about-band-postmark='voyage' />
          <CountryStamp id='about-band-stamp-mv' code='MV' ink='orange' rotate={-8} className={`stamp-cream-in-dark ${MALDIVES_STAMP}`} data-about-band-stamp='MV' />
        </>
      }
    />
  );
}

export default AboutPhotoBand;
