import React from 'react';
// Utils
import { DAILY_HERO_WORDS, dailyHeroPictures } from '@/utils/daily/dailyHeroPictures';
// Components
import PrintsHero from '@/components/common/PrintsHero';
import Postmark from '@/components/common/Postmark';
import CountryStamp from '@/components/common/CountryStamp';

// Where each stamp goes in its side's box of three prints (the same at every width, as the box
// keeps its shape): on the left a red "Guess the country" postmark on the Great Wall's plain sky
// (on Westminster's rooftops it couldn't be read) and a green stamp off Humayun's Tomb's foot; on
// the right the title card's "New every day" as a blue postmark over the Alhambra's sky, its lines
// running to its left, and an orange stamp off the Citadelle's foot. Those half on the page take
// the cream ink in dark mode (styles/prints.css .stamp-cream-in-dark); the red stays on its photo,
// as red vanishes on the navy
const GUESS = 'absolute left-[42%] top-[29%] w-[27%] -rotate-12';
const PERU = 'absolute bottom-[0%] right-[19%] w-[26%]';
const NEW_DAY = 'absolute right-[-3%] top-[-5%] w-[44%] rotate-6';
const JAPAN = 'absolute bottom-[0%] left-[17%] w-[26%]';

/**
 * The daily landmark's top (21 Dec 2026, the user's wish: "a hero similar to" Vs mode's "but with
 * 3 smaller images on each side of the text. with pictures of landmarks in them"; the page's title
 * card before): Vs mode's look (components/common/PrintsHero.jsx `printsAt` 'sides'), the words in
 * the middle and three landmark photos on prints either side (utils/daily/dailyHeroPictures.js,
 * public domain or CC0, so no credit line), each side under a postmark and a country stamp of its own.
 * `headingId` names the page, `linesId` describes it.
 */
function DailyHero({ headingId, linesId }) {
  return (
    <PrintsHero
      name='daily'
      printsAt='sides'
      headingId={headingId}
      kicker={DAILY_HERO_WORDS.kicker}
      title={DAILY_HERO_WORDS.title}
      titleSize='own'
      lines={DAILY_HERO_WORDS.lines}
      linesId={linesId}
      pictures={dailyHeroPictures()}
      sidePostmarks={{
        left: (
          <>
            <Postmark id='daily-postmark-guess' top='GUESS THE' bottom='COUNTRY' middle='globe' className={`postmark-red block h-auto ${GUESS}`} data-daily-postmark='guess' />
            <CountryStamp id='daily-hero-stamp-pe' code='PE' ink='green' rotate={-8} className={`block h-auto stamp-cream-in-dark ${PERU}`} data-daily-stamp='PE' />
          </>
        ),
        right: (
          <>
            <Postmark id='daily-postmark-new' top='NEW EVERY' bottom='DAY' waves='left' className={`postmark-blue block h-auto ${NEW_DAY}`} data-daily-postmark='new' />
            <CountryStamp id='daily-hero-stamp-jp' code='JP' ink='orange' rotate={10} className={`block h-auto stamp-cream-in-dark ${JAPAN}`} data-daily-stamp='JP' />
          </>
        ),
      }}
    />
  );
}

export default DailyHero;
