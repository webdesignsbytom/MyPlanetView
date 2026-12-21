import React from 'react';
// Utils
import { challengesBandPictures } from '@/utils/challenges/challengePictures';
// Components
import Postmark from '@/components/common/Postmark';
import {
  HERO_POSTMARK_ACROSS as ACROSS_MARK,
  HERO_POSTMARK_LEFT_INWARD as POSTMARK_LEFT,
  HERO_POSTMARK_MIDDLE as MIDDLE_MARK,
  HERO_POSTMARK_RIGHT_LOWER as POSTMARK_RIGHT,
  HeroPrintsRow,
} from '@/components/common/PageHero';

/**
 * Two photos above "How challenges work" (21 Dec 2026, the user's wish: "two images just like the
 * about page hero, with the stamps"): runners in the Brussels marathon and a snowboarder resting on
 * a snowy mountain top (utils/challenges/challengePictures.js, the page's own, CC0 and Pixabay's,
 * needing no credit line; Vs mode's friends and the bucket list's skydive until the user's word the
 * same day, and a boat passing an iceberg in the snowboarder's place until the user's wish) on
 * About's two deckle-edged prints, side by side and tilted apart, with four postmarks where
 * About's are: the site's name in brown under the left print's foot, a red "Game on" with a globe
 * and wavy lines over the right one's top corner, a green "First place" with a medal and its lines
 * to the left half way across the left one's top edge, and a blue "Finish line" with a compass and
 * wavy lines across their feet. Only pictures: hidden from screen readers (HeroPrintsRow), fetched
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
          <Postmark id='challenges-band-postmark-name' top='MY PLANET' bottom='VIEW' middle='mountains' className={`postmark-brown ${POSTMARK_LEFT}`} data-challenges-band-postmark='name' />
          <Postmark id='challenges-band-postmark-game' top='GAME' bottom='ON' middle='globe' waves className={`postmark-red ${POSTMARK_RIGHT}`} data-challenges-band-postmark='game' />
          <Postmark id='challenges-band-postmark-first' top='FIRST' bottom='PLACE' middle='medal' waves='left' className={`postmark-green ${ACROSS_MARK}`} data-challenges-band-postmark='first' />
          <Postmark id='challenges-band-postmark-finish' top='FINISH' bottom='LINE' middle='compass' waves className={`postmark-blue ${MIDDLE_MARK}`} data-challenges-band-postmark='finish' />
        </>
      }
    />
  );
}

export default ChallengesPhotoBand;
