import React from 'react';
// Data
import { aboutHero } from '@/utils/data/aboutData';
import { aboutHeroPictures } from '@/utils/about/aboutPictures';
// Components
import Postmark from '@/components/common/Postmark';
import PageHero, { HERO_POSTMARK_LEFT_INWARD as POSTMARK_LEFT } from '@/components/common/PageHero';

// "Travel stories": PageHero's HERO_POSTMARK_RIGHT_INWARD, but on a phone a little lower, further
// over the right print's top (20 Dec 2026, the user's wish: "move travel stories a little lower on
// phones"); from sm the same
const POSTMARK_RIGHT = 'absolute right-[7%] top-[14%] block h-auto w-[30%] sm:right-0 sm:top-0 sm:w-[22%]';

// "Memories made" across the two prints' feet, its ring in the middle of the box, its wavy lines
// running off to the right (20 Dec 2026, the user's wishes: "in the center and with wavy lines and
// blue", then "25% bigger"): the lines make it half as wide again, so the ring is its first third,
// which the translate puts on the middle
const MIDDLE_MARK = 'absolute bottom-0 left-1/2 block h-auto w-[30%] -translate-x-1/3 rotate-6 sm:bottom-[1%] sm:w-[19%]';
// "Par avion" over the left print's top edge, half way across it, its wavy lines running off to
// the left (20 Dec 2026, the user's wish: "further right to half way across the image. put wavy
// lines on the left. make it green"): its ring the last two thirds of its width, put on the print's
// middle by the translate (PageHero's left print: from sm 9% in and 44% wide, its middle at 31%;
// on a phone at the left, 58% wide, its middle at 29%, half above its top edge)
const ACROSS_MARK = 'absolute left-[29%] top-[-6%] block h-auto w-[24%] -translate-x-2/3 -rotate-12 sm:left-[31%] sm:top-[1%] sm:w-[15%]';

// Where its postmarks go, inside the prints' box: from sm as every page hero's; on phones each
// moved in diagonally, towards the prints (20 Dec 2026, the user's wish: PageHero's
// HERO_POSTMARK_LEFT_INWARD and _RIGHT_INWARD, which Pricing's top shares)

/**
 * The About page's top (17 Dec 2026, the user's design; drawn by PageHero, which the challenges
 * pages share since 19 Dec 2026): in the middle, the site's name between gold lines, the page's
 * one h1 ("About us") large, a gold swash, a line in large italics and the words under it
 * (#about-subtitle, the page's description), then two photos on deckle-edged prints side by
 * side, a red "Travel stories" postmark on the right one's top corner and a brown one with the
 * site's name on the left one's bottom corner, both inside the prints' box; since 20 Dec 2026 (the
 * user's wish: "need 2 more stamps") a green "Par avion" with wavy lines to its left, half way across
 * the left one's top edge, and a blue "Memories made" with a ship and wavy lines in the middle,
 * across their feet (above). The prints need no credit line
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
          <Postmark id='about-postmark-avion' top='PAR' bottom='AVION' waves='left' className={`postmark-green ${ACROSS_MARK}`} data-about-postmark='avion' />
          <Postmark id='about-postmark-memories' top='MEMORIES' bottom='MADE' middle='ship' waves className={`postmark-blue ${MIDDLE_MARK}`} data-about-postmark='memories' />
        </>
      }
    />
  );
}

export default AboutHero;
