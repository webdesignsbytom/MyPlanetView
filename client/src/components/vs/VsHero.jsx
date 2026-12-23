import React from 'react';
// Utils
import { vsHeroPictures } from '@/utils/vs/vsHeroPictures';
import { VS_HERO_WORDS } from '@/utils/vs/vsWords';
// Components
import PrintsHero from '@/components/common/PrintsHero';
import Postmark from '@/components/common/Postmark';
import CountryStamp from '@/components/common/CountryStamp';
import { LOADING_STAMPS } from '@/components/common/passportStampArt';

// Where each stamp goes (21 Dec 2026, the user's wish: "we need some stamps over the hero image"),
// with four prints, two either side (the same day, the user's wish: "make it 4 images in both";
// PrintsHero's SIDE_PAIRS): from sm in its side's square box, the same at every width as the box
// keeps its shape, and on a phone (`max-sm:`) in the one box of two rows of two. A red "Head to
// head" postmark on the left side's top print, and a green Brazil stamp off the foot of the print
// under it; a blue "Air mail" over the right side's top print, its lines running to its left, and
// an orange Thailand stamp off the foot of the print under it. All over the prints (`z-20`: the
// lower ones are in front). Those half on the page take the cream ink in dark mode
// (styles/prints.css .stamp-cream-in-dark), and the red stays on the photo, as red vanishes on the navy.
// Since 23 Dec 2026 (the user's wish: the daily landmark's mix of stamps) the two city stamps larger,
// and Bangkok's a double rectangle, so they aren't two ovals
const STAMP = 'absolute z-20 block h-auto';
const HEAD_TO_HEAD = `${STAMP} -rotate-12 max-sm:left-[2%] max-sm:top-[1%] max-sm:w-[18%] sm:left-[4%] sm:top-[3%] sm:w-[24%]`;
const BRAZIL = `${STAMP} max-sm:bottom-[-23%] max-sm:left-[22%] max-sm:w-[31%] sm:bottom-[-16%] sm:left-[10%] sm:w-[46%]`;
const AIR_MAIL = `${STAMP} rotate-6 max-sm:right-[-1%] max-sm:top-[-12%] max-sm:w-[28%] sm:right-[-2%] sm:top-[-9%] sm:w-[38%]`;
const THAILAND = `${STAMP} max-sm:bottom-[-25%] max-sm:right-[1%] max-sm:w-[31%] sm:bottom-[-16%] sm:right-[6%] sm:w-[46%]`;
export const BANGKOK = { ...LOADING_STAMPS.find((stamp) => stamp.code === 'TH'), shape: 'rectangle', date: '03 JAN 2020', word: 'ARRIVAL' };

/**
 * Vs mode's top (19 Dec 2026, the user's wish: "like the bucket list page, but with text in the
 * center and a image either side of travellers having fun somewhere beautiful"): the bucket list's
 * look (components/common/PrintsHero.jsx) with the words in the middle and two prints either side
 * (21 Dec 2026, the user's wish: "make it 4 images in both"; utils/vs/vsHeroPictures.js, so no
 * credit line), under two postmarks and two of the map loading screen's country stamps (21 Dec
 * 2026, above). `linesId` is the page's description. A comparison's own page gives its `kicker`,
 * its title (`titleSize` 'own', as people write long ones) and its `lines` (21 Dec 2026, the user's
 * wish: "now this page need style updates"), and its own four photos (`pictures`,
 * utils/vs/vsHeroPictures.js vsGroupHeroPictures), as no page's photo is used on another.
 */
function VsHero({
  headingId,
  linesId,
  kicker = VS_HERO_WORDS.kicker,
  title = VS_HERO_WORDS.title,
  titleSize = 'large',
  lines = VS_HERO_WORDS.lines,
  pictures = vsHeroPictures(),
}) {
  return (
    <PrintsHero
      name='vs'
      printsAt='sides'
      headingId={headingId}
      kicker={kicker}
      title={title}
      titleSize={titleSize}
      lines={lines}
      linesId={linesId}
      pictures={pictures}
      sidePostmarks={{
        left: (
          <>
            <Postmark id='vs-postmark-head' top='HEAD TO' bottom='HEAD' middle='medal' className={`postmark-red ${HEAD_TO_HEAD}`} data-vs-postmark='head' />
            <CountryStamp id='vs-hero-stamp-br' code='BR' ink='green' rotate={-8} className={`stamp-cream-in-dark ${BRAZIL}`} data-vs-stamp='BR' />
          </>
        ),
        right: (
          <>
            <Postmark id='vs-postmark-air' top='AIR' bottom='MAIL' waves='left' className={`postmark-blue ${AIR_MAIL}`} data-vs-postmark='air' />
            <CountryStamp id='vs-hero-stamp-th' code='TH' stamp={BANGKOK} ink='orange' rotate={10} className={`stamp-cream-in-dark ${THAILAND}`} data-vs-stamp='TH' />
          </>
        ),
      }}
    />
  );
}

export default VsHero;
