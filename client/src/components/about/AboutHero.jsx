import React from 'react';
// Data
import { aboutHero } from '@/utils/data/aboutData';
import { aboutHeroPictures } from '@/utils/about/aboutPictures';
// Components
import Postmark from '@/components/common/Postmark';
import PageHero, { HERO_POSTMARK_LEFT, HERO_POSTMARK_RIGHT } from '@/components/common/PageHero';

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
          <Postmark id='about-postmark-name' top='MY PLANET' bottom='VIEW' middle='mountains' className={`postmark-brown ${HERO_POSTMARK_LEFT}`} data-about-postmark='name' />
          <Postmark id='about-postmark-stories' top='TRAVEL' bottom='STORIES' waves className={`postmark-red ${HERO_POSTMARK_RIGHT}`} data-about-postmark='stories' />
        </>
      }
    />
  );
}

export default AboutHero;
