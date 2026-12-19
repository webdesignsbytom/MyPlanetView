import React from 'react';
// Utils
import { PASSPORT_HERO_WORDS, passportHeroPictures } from '@/utils/passport/passportHero';
// Components
import PrintsHero from '@/components/common/PrintsHero';
import CountryStamp from '@/components/common/CountryStamp';

// Country stamps from the map's loading screen (components/common/CountryStamp.jsx; 19 Dec 2026, the
// user's wishes: "country stamps from the loading map page instead of these little ones", the
// postmarks, then "more randomly placed so they are on the photo and the background"), each its own
// country, shape, ink and tilt, scattered round three prints (Seville behind on the left, Abu
// Simbel behind on the right, the Eiffel Tower in front, lower in the middle: PrintsHero's three):
// Spain's off Seville's foot onto the page, France's in the tower's sky, Egypt's off Abu Simbel's
// foot onto the page and Japan's off the tower's corner; then along the top (the same day, the
// user's wish: "about 15% bigger and add some more at the top"), Morocco's off Seville's top corner
// onto the page, Singapore's where the two prints behind meet, and Australia's off Abu Simbel's top
// corner onto the page. Those half on the page are never in the cream ink, which vanishes on light
// mode's cream paper; red and green take the cream ink in dark mode, where they vanish on the navy
// (`onPage`, styles/prints.css .stamp-cream-in-dark). As wide as `w-[…]` of the prints' box
const STAMPS = [
  { code: 'MA', ink: 'deep', rotate: -10, place: 'left-0 top-0 w-[24%]', onPage: true },
  { code: 'SG', ink: 'orange', rotate: 8, place: 'left-[39%] top-0 w-[22%]' },
  { code: 'AU', ink: 'green', rotate: 12, place: 'right-0 top-0 w-[22%]', onPage: true },
  { code: 'ES', ink: 'deep', rotate: -12, place: 'left-[1%] top-[49%] w-[24%]', onPage: true },
  { code: 'FR', ink: 'deep', rotate: 6, place: 'left-[24%] top-[41%] w-[21%]' },
  { code: 'EG', ink: 'orange', rotate: 10, place: 'right-0 top-[44%] w-[22%]' },
  { code: 'JP', ink: 'green', rotate: -8, place: 'bottom-[2%] right-[4%] w-[25%]', onPage: true },
];

/**
 * The passport page's top (19 Dec 2026, the user's wish: "a hero like the bucket list page but
 * with the drop down menu in the hero"): the bucket list's look (components/common/PrintsHero.jsx),
 * the map's name as the page's h1 (`title`, someone's own, so set smaller and wrapping), the two
 * lines, then `children` under them ("Switch passport" and the links), beside three landmark prints
 * under four of the loading screen's country stamps (above; utils/passport/passportHero.js, public domain, so no
 * credit line). `linesId` is the page's description.
 */
function PassportHero({ headingId, linesId, title, children }) {
  return (
    <PrintsHero
      name='passport'
      headingId={headingId}
      kicker={PASSPORT_HERO_WORDS.kicker}
      title={title}
      titleSize='own'
      lines={PASSPORT_HERO_WORDS.lines}
      linesId={linesId}
      pictures={passportHeroPictures()}
      postmark={STAMPS.map(({ code, ink, rotate, place, onPage }) => (
        <CountryStamp
          key={code}
          id={`passport-hero-stamp-${code}`}
          code={code}
          ink={ink}
          rotate={rotate}
          className={`absolute block h-auto ${place} ${onPage ? 'stamp-cream-in-dark' : ''}`}
          data-passport-stamp={code}
        />
      ))}
    >
      {children}
    </PrintsHero>
  );
}

export default PassportHero;
