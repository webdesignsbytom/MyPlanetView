import React from 'react';
// Data
import { aboutHero } from '@/utils/data/aboutData';
import { aboutHeroPictures } from '@/utils/about/aboutPictures';
// Components
import Postmark from '@/components/common/Postmark';
import PageHero from '@/components/common/PageHero';

// Where its postmarks go, inside the prints' box: from sm as every page hero's (PageHero's
// HERO_POSTMARK_LEFT and _RIGHT); on phones each moved in diagonally, towards the prints (20 Dec
// 2026, the user's wish: "move these stamps in diagonally to be closer to the images"), the
// brown one up and right, just under the left print's foot, the red one down and left, just over
// the right print's top, both still on the paper
const POSTMARK_LEFT = 'absolute bottom-[17%] left-[13%] block h-auto w-[18%] sm:bottom-0 sm:left-0 sm:w-[12%]';
const POSTMARK_RIGHT = 'absolute right-[7%] top-[8%] block h-auto w-[30%] sm:right-0 sm:top-0 sm:w-[22%]';

/**
 * The About page's top (17 Dec 2026, the user's design; drawn by PageHero, which the challenges
 * pages share since 19 Dec 2026): in the middle, the site's name between gold lines, the page's
 * one h1 ("About us") large, a gold swash, a line in large italics and the words under it
 * (#about-subtitle, the page's description), then two photos on deckle-edged prints side by
 * side, a red "Travel stories" postmark on the right one's top corner and a brown one with the
 * site's name on the left one's bottom corner, both inside the prints' box. The prints are
 * public domain or CC0, so there's no credit line (utils/about/aboutPictures.js).
 */
function AboutHero() {
  return (
    <PageHero
      name='about'
      className='about-paper'
      headingId='about-title'
      kicker={aboutHero.kicker}
      title={aboutHero.title}
      tagline={aboutHero.tagline}
      intro={aboutHero.intro}
      introId='about-subtitle'
      pictures={aboutHeroPictures()}
      postmarks={
        <>
          <Postmark id='about-postmark-name' top='MY PLANET' bottom='VIEW' middle='mountains' className={`postmark-brown ${POSTMARK_LEFT}`} data-about-postmark='name' />
          <Postmark id='about-postmark-stories' top='TRAVEL' bottom='STORIES' waves className={`postmark-red ${POSTMARK_RIGHT}`} data-about-postmark='stories' />
        </>
      }
    />
  );
}

export default AboutHero;
