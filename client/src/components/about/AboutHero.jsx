import React from 'react';
// Data
import { aboutHero } from '@/utils/data/aboutData';
import { aboutHeroPictures } from '@/utils/about/aboutPictures';
// Components
import GoldSwash from '@/components/common/GoldSwash';
import LinedKicker from '@/components/common/LinedKicker';
import Postmark from '@/components/common/Postmark';
import { HeroPrint } from '@/components/common/PrintsHero';

// Where each print goes, left then right: from sm side by side, tilted apart, just touching in
// the middle, room at the bottom left for the brown postmark, mostly on the paper, as a dark photo
// hid its ink; on phones bigger and staggered, the postmarks on the paper beside them
const PRINT_PLACES = [
  'left-0 top-[4%] w-[58%] -rotate-[5deg] sm:left-[9%] sm:top-[8%] sm:w-[44%]',
  'right-0 top-[34%] w-[58%] rotate-[4deg] sm:right-[3%] sm:top-[2%] sm:w-[45%]',
];

/**
 * The About page's top (17 Dec 2026, the user's design): in the middle, the site's name between
 * gold lines, the page's one h1 ("About us") large, a gold swash, a line in large italics and the
 * words under it (#about-subtitle, the page's description), then two photos on deckle-edged
 * prints side by side (the bucket list's and FAQ's prints, components/common/PrintsHero.jsx
 * HeroPrint), a red "Travel stories" postmark on the right one's top corner and a brown one with
 * the site's name on the left one's bottom corner, both inside the prints' box. The prints are
 * public domain or CC0, so there's no credit line (utils/about/aboutPictures.js).
 */
function AboutHero() {
  const [left, right] = aboutHeroPictures();
  return (
    <header data-about-hero='' className='about-paper grid justify-items-center gap-5 pb-2 text-center'>
      <LinedKicker>{aboutHero.kicker}</LinedKicker>
      <h1 id='about-title' className='text-[3.25rem] font-bold uppercase leading-none tracking-wide focus:outline-none sm:text-7xl xl:text-8xl'>
        {aboutHero.title}
      </h1>
      <GoldSwash className='h-4 w-48 text-ground-gold sm:w-64' />
      <p className='max-w-4xl text-2xl font-bold italic leading-snug sm:text-3xl'>{aboutHero.tagline}</p>
      <p id='about-subtitle' className='about-muted max-w-3xl text-lg italic leading-relaxed sm:text-xl'>
        {aboutHero.intro}
      </p>
      <div aria-hidden='true' data-about-prints='' className='relative aspect-[4/3] w-full max-w-5xl sm:aspect-[5/2]'>
        <HeroPrint name='about' picture={left} photoAspect='3/2' className={PRINT_PLACES[0]} />
        <HeroPrint name='about' picture={right} photoAspect='3/2' className={PRINT_PLACES[1]} />
        <Postmark
          id='about-postmark-name'
          top='MY PLANET'
          bottom='VIEW'
          middle='mountains'
          className='postmark-brown absolute bottom-0 left-[2%] block h-auto w-[18%] sm:left-0 sm:w-[12%]'
          data-about-postmark='name'
        />
        <Postmark
          id='about-postmark-stories'
          top='TRAVEL'
          bottom='STORIES'
          waves
          className='postmark-red absolute right-0 top-0 block h-auto w-[30%] sm:w-[22%]'
          data-about-postmark='stories'
        />
      </div>
    </header>
  );
}

export default AboutHero;
