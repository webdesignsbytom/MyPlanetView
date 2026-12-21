import React from 'react';
// Utils
import { vsHeroPictures } from '@/utils/vs/vsHeroPictures';
import { VS_HERO_WORDS } from '@/utils/vs/vsWords';
// Components
import PrintsHero from '@/components/common/PrintsHero';
import Postmark from '@/components/common/Postmark';
import CountryStamp from '@/components/common/CountryStamp';

// Where each stamp goes in the prints' box (21 Dec 2026, the user's wish: "we need some stamps over
// the hero image"): from lg the box is the whole row, a print in its left and right thirds; before
// lg the two prints side by side under the words, so each place is given for both. A red "Head to
// head" postmark on the left print's top corner and a green Brazil stamp off its foot; a blue "Air
// mail" over the right print's top, its lines running to its left, and an orange Thailand stamp off
// its foot. Those half on the page take the cream ink in dark mode (styles/prints.css
// .stamp-cream-in-dark), and the red stays on the photo, as red vanishes on the navy
const HEAD_TO_HEAD = 'absolute left-[6%] top-[2%] w-[20%] -rotate-12 lg:left-[3%] lg:top-[2%] lg:w-[9%]';
const AIR_MAIL = 'absolute right-[2%] top-[-14%] w-[34%] rotate-6 lg:right-[2%] lg:top-[-16%] lg:w-[16%]';
const BRAZIL = 'absolute bottom-[-14%] left-[24%] w-[24%] lg:bottom-[-12%] lg:left-[20%] lg:w-[12%]';
const THAILAND = 'absolute bottom-[-16%] right-[6%] w-[24%] lg:bottom-[-16%] lg:right-[3%] lg:w-[12%]';

/**
 * Vs mode's top (19 Dec 2026, the user's wish: "like the bucket list page, but with text in the
 * center and a image either side of travellers having fun somewhere beautiful"): the bucket list's
 * look (components/common/PrintsHero.jsx) with the words in the middle and a print either side
 * (utils/vs/vsHeroPictures.js, so no credit line), under two postmarks and two of the map loading
 * screen's country stamps (21 Dec 2026, above). `linesId` is the page's description. A comparison's
 * own page gives its `kicker`, its title (`titleSize` 'own', as people write long ones) and its
 * `lines` (21 Dec 2026, the user's wish: "now this page need style updates"), and its own two photos
 * (`pictures`, utils/vs/vsHeroPictures.js vsGroupHeroPictures), as no page's photo is used on another.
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
      postmark={
        <>
          <Postmark id='vs-postmark-head' top='HEAD TO' bottom='HEAD' middle='medal' className={`postmark-red block h-auto ${HEAD_TO_HEAD}`} data-vs-postmark='head' />
          <CountryStamp id='vs-hero-stamp-br' code='BR' ink='green' rotate={-8} className={`block h-auto stamp-cream-in-dark ${BRAZIL}`} data-vs-stamp='BR' />
          <Postmark id='vs-postmark-air' top='AIR' bottom='MAIL' waves='left' className={`postmark-blue block h-auto ${AIR_MAIL}`} data-vs-postmark='air' />
          <CountryStamp id='vs-hero-stamp-th' code='TH' ink='orange' rotate={10} className={`block h-auto stamp-cream-in-dark ${THAILAND}`} data-vs-stamp='TH' />
        </>
      }
    />
  );
}

export default VsHero;
