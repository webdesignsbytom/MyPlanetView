import React from 'react';
// Utils
import { vsHeroPictures } from '@/utils/vs/vsHeroPictures';
import { VS_HERO_WORDS } from '@/utils/vs/vsWords';
// Components
import PrintsHero from '@/components/common/PrintsHero';

/**
 * Vs mode's top (19 Dec 2026, the user's wish: "like the bucket list page, but with text in the
 * center and a image either side of travellers having fun somewhere beautiful"): the bucket list's
 * look (components/common/PrintsHero.jsx) with the words in the middle and a print either side,
 * friends laughing above a green valley and friends cheering at sunset (utils/vs/vsHeroPictures.js,
 * CC0, so no credit line). `linesId` is the page's description.
 */
function VsHero({ headingId, linesId }) {
  return (
    <PrintsHero
      name='vs'
      printsAt='sides'
      headingId={headingId}
      kicker={VS_HERO_WORDS.kicker}
      title={VS_HERO_WORDS.title}
      lines={VS_HERO_WORDS.lines}
      linesId={linesId}
      pictures={vsHeroPictures()}
    />
  );
}

export default VsHero;
