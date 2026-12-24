import React from 'react';
// Data
import { aboutHero } from '@/utils/data/aboutData';
import { aboutHeroPictures } from '@/utils/about/aboutPictures';
// Components
import CountryStamp from '@/components/common/CountryStamp';
import Postmark from '@/components/common/Postmark';
import PageHero, { HERO_POSTMARK_LEFT_INWARD as POSTMARK_LEFT, HERO_POSTMARK_RIGHT_LOWER as POSTMARK_RIGHT } from '@/components/common/PageHero';

// Where its stamps go, inside the prints' box (PageHero's, each with its story there): the site's
// name under the left print's foot and "Travel stories" over the right one's top corner, two
// postmarks; then two of the map loading screen's country stamps (22 Dec 2026, the user's wish: "a
// combination of these country stamps and the little stamps", in "Par avion"'s and "Memories
// made"'s places): France's, for the words "par avion", green, half way across the left print's
// top edge, and Turkey's, for the page's couple in Cappadocia, orange, across the prints' feet.
// Both half on the page, so never in the cream ink, and in it in dark mode (.stamp-cream-in-dark)
// France's on the left print's top edge, mostly on the paper above it, where it reads (23 Dec 2026:
// over the sunset's dark figures it didn't), as the daily landmark's Sydney sits
const FRANCE_STAMP = 'absolute left-[29%] top-[-13%] block h-auto w-[28%] -translate-x-1/2 sm:left-[31%] sm:top-[-11%] sm:w-[19%]';
const TURKEY_STAMP = 'absolute bottom-[-3%] left-1/2 block h-auto w-[29%] -translate-x-1/2 sm:bottom-[-2%] sm:w-[19%]';

/**
 * The About page's top (17 Dec 2026, the user's design; drawn by PageHero, which the challenges
 * pages share since 19 Dec 2026): in the middle, the site's name between gold lines, the page's
 * one h1 ("About us") large, a gold swash, a line in large italics and the words under it
 * (#about-subtitle, the page's description), then two photos on deckle-edged prints side by
 * side, a red "Travel stories" postmark on the right one's top corner and a brown one with the
 * site's name on the left one's bottom corner, both inside the prints' box, and France's and
 * Turkey's country stamps (above). The prints need no credit line
 * (utils/about/aboutPictures.js).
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
          <CountryStamp id='about-hero-stamp-fr' code='FR' ink='green' rotate={-12} className={`stamp-cream-in-dark ${FRANCE_STAMP}`} data-about-stamp='FR' />
          <CountryStamp id='about-hero-stamp-tr' code='TR' ink='orange' rotate={6} className={`stamp-cream-in-dark ${TURKEY_STAMP}`} data-about-stamp='TR' />
        </>
      }
    />
  );
}

export default AboutHero;
