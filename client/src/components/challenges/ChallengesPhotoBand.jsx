import React from 'react';
// Utils
import { challengesBandPictures } from '@/utils/challenges/challengePictures';
// Components
import CountryStamp from '@/components/common/CountryStamp';
import { LOADING_STAMPS } from '@/components/common/passportStampArt';
import Postmark from '@/components/common/Postmark';
import { HERO_POSTMARK_ACROSS as ACROSS_MARK, HERO_POSTMARK_MIDDLE as MIDDLE_MARK, HeroPrintsRow } from '@/components/common/PageHero';

// Two of the map loading screen's country stamps (22 Dec 2026, the user's wish: "a combination of
// these country stamps and the little stamps", in the site's name's and "Game on"'s places), each
// for its print: Belgium's, for the Brussels marathon, under the left print's foot, and Austria's,
// for the snowboarder's Alps, over the right one's top corner (on a phone, where that print is lower, lower too). Half on the page, so in the cream
// ink in dark mode (.stamp-cream-in-dark)
// Both bigger on a phone, and Vienna's a hexagon, so the two city stamps aren't both rosettes (23 Dec
// 2026, the user's wish: every page's prints with the daily landmark's mix of stamps)
const BELGIUM_STAMP = 'absolute bottom-[16%] left-[8%] block h-auto w-[34%] sm:bottom-[-3%] sm:left-[-1%] sm:w-[21%]';
const AUSTRIA_STAMP = 'absolute right-[2%] top-[29%] block h-auto w-[36%] sm:right-[-1%] sm:top-[-4%] sm:w-[19%]';
const VIENNA = { ...LOADING_STAMPS.find((stamp) => stamp.code === 'AT'), shape: 'hexagon' };

/**
 * Two photos above "How challenges work" (21 Dec 2026, the user's wish: "two images just like the
 * about page hero, with the stamps"): runners in the Brussels marathon and a snowboarder resting on
 * a snowy mountain top (utils/challenges/challengePictures.js, the page's own, CC0 and Pixabay's,
 * needing no credit line; Vs mode's friends and the bucket list's skydive until the user's word the
 * same day, and a boat passing an iceberg in the snowboarder's place until the user's wish) on
 * About's two deckle-edged prints, side by side and tilted apart, with two country stamps (above)
 * and two postmarks: a green "First place" with a medal and its lines to the left half way across
 * the left one's top edge, and a blue "Finish line" with a compass and wavy lines across their feet. Only pictures: hidden from screen readers (HeroPrintsRow), fetched
 * as they near the screen.
 */
function ChallengesPhotoBand() {
  return (
    <HeroPrintsRow
      name='challenges-band'
      className='justify-self-center'
      pictures={challengesBandPictures()}
      lazy
      postmarks={
        <>
          <CountryStamp id='challenges-band-stamp-be' code='BE' ink='deep' rotate={-8} className={`stamp-cream-in-dark ${BELGIUM_STAMP}`} data-challenges-band-stamp='BE' />
          <CountryStamp id='challenges-band-stamp-at' code='AT' stamp={VIENNA} ink='orange' rotate={8} className={`stamp-cream-in-dark ${AUSTRIA_STAMP}`} data-challenges-band-stamp='AT' />
          <Postmark id='challenges-band-postmark-first' top='FIRST' bottom='PLACE' middle='medal' waves='left' className={`postmark-green ${ACROSS_MARK}`} data-challenges-band-postmark='first' />
          <Postmark id='challenges-band-postmark-finish' top='FINISH' bottom='LINE' middle='compass' waves className={`postmark-blue ${MIDDLE_MARK}`} data-challenges-band-postmark='finish' />
        </>
      }
    />
  );
}

export default ChallengesPhotoBand;
