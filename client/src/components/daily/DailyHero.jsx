import React from 'react';
// Utils
import { DAILY_HERO_WORDS, dailyHeroPictures } from '@/utils/daily/dailyHeroPictures';
// Components
import PrintsHero from '@/components/common/PrintsHero';
import Postmark from '@/components/common/Postmark';
import CountryStamp from '@/components/common/CountryStamp';

// Eight stamps, four a side (21 Dec 2026, the user's wish: "add 4 more stamps, and make them
// bigger"), each with two places: from sm in its side's box of three prints (the same at every
// width, as the box keeps its shape), and on a phone (`max-sm:`) in the one box of five prints
// laid out from its middle, where they ring the prints, their words on a photo or the page rather
// than a print's white edge (in dark mode the cream ink vanishes there). All over the prints
// (`z-20`: the middle print is in front of its side's others).
//
// None hides a landmark (21 Dec 2026, the Sydney Opera House, the Taj Mahal, Angkor Wat and
// Itsukushima Shrine in four prints): Angkor's towers fill its sky, so it has none. The left
// side: a red "Guess the country" postmark on the Taj Mahal's sky right of its dome, over its far
// minaret (the middle print on a phone too), a brown "Where in the world?" on the page by the
// Sydney Opera House's foot (beside the middle print on a phone), India's green stamp off Humayun's
// Tomb's foot (hanging off the bottom two's on a phone) and Australia's orange one on the page above
// the Taj Mahal, by the Opera House (hanging over its top corner on a phone). The right
// side: the title card's "New every day" as a blue postmark on Uluru's pale sky, its lines running
// to its left (hanging over the top two's meeting corners on a phone), a green "Six tries to guess"
// with the game's six squares on the page by the words, Japan's orange stamp off Itsukushima's
// foot (hanging off it at the bottom right on a phone) and Cambodia's red one, for Angkor Wat above
// it, half on Uluru's far edge (hanging off Uluru's foot on a phone). Each country stamp is a
// country in the prints (22 Dec 2026, the user's wish: stamps "relevant to the page"; Peru, Egypt
// and Canada before). Those half on the page take the cream ink in dark
// mode (styles/prints.css .stamp-cream-in-dark), and the brown and green postmarks there are laid
// on in gold and sage; the red postmark stays on its photo, as red vanishes on the navy
const STAMP = 'absolute z-20 block h-auto';
const GUESS = `${STAMP} -rotate-12 max-sm:left-[56%] max-sm:top-[27%] max-sm:w-[21%] sm:right-[-3%] sm:top-[26%] sm:w-[28%]`;
const WHERE = `${STAMP} rotate-6 max-sm:left-0 max-sm:top-[38%] max-sm:w-[22%] sm:left-[-4%] sm:top-[37%] sm:w-[28%]`;
const INDIA = `${STAMP} max-sm:bottom-[-13%] max-sm:left-[37%] max-sm:w-[26%] sm:bottom-[-3%] sm:right-[8%] sm:w-[32%]`;
const AUSTRALIA = `${STAMP} max-sm:left-[-2%] max-sm:top-[-11%] max-sm:w-[28%] sm:right-[-2%] sm:top-[-3%] sm:w-[38%]`;
const NEW_DAY = `${STAMP} rotate-3 max-sm:left-[27%] max-sm:top-[-11%] max-sm:w-[34%] sm:left-[36%] sm:top-[28%] sm:w-[40%]`;
const SIX_TRIES = `${STAMP} -rotate-6 max-sm:right-0 max-sm:top-[39%] max-sm:w-[22%] sm:left-[-1%] sm:top-[-2%] sm:w-[31%]`;
const JAPAN = `${STAMP} max-sm:bottom-[-10%] max-sm:right-0 max-sm:w-[24%] sm:bottom-[-3%] sm:left-[12%] sm:w-[32%]`;
const CAMBODIA = `${STAMP} max-sm:bottom-[-12%] max-sm:left-0 max-sm:w-[26%] sm:right-[-4%] sm:top-[48%] sm:w-[34%]`;

// The game's six tries as the shared result's squares, in the middle of the "Six tries" postmark:
// two rows of three round its middle
const SIX_SQUARES = (
  <g fill='currentColor' data-postmark-middle='squares'>
    {[0, 1, 2, 3, 4, 5].map((index) => (
      <rect key={index} x={71 + (index % 3) * 21} y={82 + Math.floor(index / 3) * 21} width='16' height='16' rx='2' />
    ))}
  </g>
);

/**
 * The daily landmark's top (21 Dec 2026, the user's wish: "a hero similar to" Vs mode's "but with
 * 3 smaller images on each side of the text. with pictures of landmarks in them"; the page's title
 * card before): Vs mode's look (components/common/PrintsHero.jsx `printsAt` 'sides'), the words in
 * the middle and three landmark photos on prints either side, the middle ones the biggest
 * (utils/daily/dailyHeroPictures.js; no credit line, the credits page credits each), each side under two
 * postmarks and two country stamps of its own; on a phone five of the prints from the middle of one
 * box, the eight stamps round them. `headingId` names the page, `linesId` describes it.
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
            <Postmark id='daily-postmark-guess' top='GUESS THE' bottom='COUNTRY' middle='globe' className={`postmark-red ${GUESS}`} data-daily-postmark='guess' />
            <Postmark id='daily-postmark-where' top='WHERE IN' bottom='THE WORLD?' middle='compass' className={`postmark-brown ${WHERE}`} data-daily-postmark='where' />
            <CountryStamp id='daily-hero-stamp-in' code='IN' ink='green' rotate={-8} className={`stamp-cream-in-dark ${INDIA}`} data-daily-stamp='IN' />
            <CountryStamp id='daily-hero-stamp-au' code='AU' ink='orange' rotate={6} className={`stamp-cream-in-dark ${AUSTRALIA}`} data-daily-stamp='AU' />
          </>
        ),
        right: (
          <>
            <Postmark id='daily-postmark-new' top='NEW EVERY' bottom='DAY' waves='left' className={`postmark-blue ${NEW_DAY}`} data-daily-postmark='new' />
            <Postmark id='daily-postmark-six' top='SIX TRIES' bottom='TO GUESS' middle={SIX_SQUARES} className={`postmark-green ${SIX_TRIES}`} data-daily-postmark='six' />
            <CountryStamp id='daily-hero-stamp-jp' code='JP' ink='orange' rotate={10} className={`stamp-cream-in-dark ${JAPAN}`} data-daily-stamp='JP' />
            <CountryStamp id='daily-hero-stamp-kh' code='KH' ink='deep' rotate={-6} className={`stamp-cream-in-dark ${CAMBODIA}`} data-daily-stamp='KH' />
          </>
        ),
      }}
    />
  );
}

export default DailyHero;
