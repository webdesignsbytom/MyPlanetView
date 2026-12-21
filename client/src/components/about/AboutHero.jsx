import React from 'react';
// Data
import { aboutHero } from '@/utils/data/aboutData';
import { aboutHeroPictures } from '@/utils/about/aboutPictures';
// Components
import Postmark from '@/components/common/Postmark';
import PageHero, {
  HERO_POSTMARK_ACROSS as ACROSS_MARK,
  HERO_POSTMARK_LEFT_INWARD as POSTMARK_LEFT,
  HERO_POSTMARK_MIDDLE as MIDDLE_MARK,
  HERO_POSTMARK_RIGHT_LOWER as POSTMARK_RIGHT,
} from '@/components/common/PageHero';

// Where its postmarks go, inside the prints' box (PageHero's, each with its story there): the
// site's name under the left print's foot, "Travel stories" over the right one's top corner, "Par
// avion" (green, 20 Dec 2026) half way across the left one's top edge and "Memories made" (blue)
// across their feet. The challenges page's two prints above its questions share them (21 Dec 2026)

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
