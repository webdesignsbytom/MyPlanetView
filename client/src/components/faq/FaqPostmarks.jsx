import React from 'react';
// Components
import CountryStamp from '@/components/common/CountryStamp';
import Postmark from '@/components/common/Postmark';

// Where each goes in the prints' box (components/common/PrintsHero.jsx PRINT_LAYOUTS[4]: the world
// map top left, a country's map top right, the passport bottom left, the whole world bottom
// right), each its own size and tilt, clear of the passport's own stamps, all inside the hero (the user's report: one over the top
// print ran out over the bar)
const GUIDE = 'absolute bottom-[4%] right-[8%] block h-auto w-[22%]';
// "Air mail" in the site's name's place on the world map's corner since 22 Dec 2026, so the hero
// keeps its one blue stamp
const AIR_MAIL = 'absolute left-[1%] top-[4%] block h-auto w-[12%] -rotate-[8deg]';
// The United States' country stamp, for the country map's print under it (22 Dec 2026), where "Air
// mail" was, over its top corner
const USA_STAMP = 'stamp-cream-in-dark absolute right-0 top-[1%] block h-auto w-[20%]';
// France's country stamp, Paris, in the middle where "Questions answered" was, over the world map's
// corner (23 Dec 2026, the user's wish: "make the center stamp one of the city stamps"); France for
// the passport's own page under it
const FRANCE_STAMP = 'stamp-cream-in-dark absolute left-[32%] top-[20%] block h-auto w-[22%]';
// In the passport print's bottom-left corner, half off it over its foot, its wavy lines running
// off to the right (20 Dec 2026, the user's wishes: "need stamp on the bottom left image in the
// bottom left corner ... a different colour and with wavy lines", then "move the one over the
// passport image down so its half off the image")
const PASSPORT = 'absolute bottom-[1%] left-[8%] block h-auto w-[16.5%] -rotate-[6deg]';

/**
 * The FAQ hero's postmarks (components/common/Postmark.jsx), on its prints of the site: the red
 * "Travel guide" with its plane and lines to the right, on the front print's corner (17 Dec 2026,
 * the user's design and wish), then three more (19 Dec 2026, the user's wish: "add some more stamps
 * on the faq hero"), as the countries index's: the site's name with its mountains on the world
 * map's corner, "Air mail" on the country map's, and a red "Questions answered" with its lines to
 * the left on the world map's open sea, clear of the passport's own stamps, and (20 Dec 2026, the
 * user's wish) a green "Passport control" with its lines to the right in the passport's bottom-left
 * corner. Since the same day (the user's wish: "all the stamps on the faq page are planes. change
 * them up ... and make 1 blue") only "Air mail" has a plane, and it's blue; "Questions answered"
 * has a compass rose, "Travel guide" a globe and "Passport control" a ship. Red, brown, green or
 * blue, letting the prints show through (styles/prints.css; the brown turns gold, the green a sage
 * and the blue a lighter one in dark mode). Since 22 Dec 2026 (the user's wish: "a combination of
 * these country stamps and the little stamps") the United States' country stamp from the map's
 * loading screen is on the country map's print, the United States', in "Air mail"'s place, and
 * "Air mail" in the site's name's, which went; since 23 Dec 2026 (the user's wish) France's, Paris,
 * in "Questions answered"'s place in the middle. Since 25 Dec 2026 (the user's wish: "too many red
 * badges on the faq page, switch up the colours to unique ones") each stamp its own ink: Air mail
 * blue, Paris the one red (deep), San Francisco orange, Travel guide brown, Passport control green.
 * Decorative, inside the hero's hidden prints.
 */
function FaqPostmarks() {
  return (
    <>
      <Postmark id='faq-postmark-air' top='AIR' bottom='MAIL' className={`postmark-blue ${AIR_MAIL}`} data-faq-postmark='air' />
      <CountryStamp id='faq-hero-stamp-us' code='US' ink='orange' rotate={10} className={USA_STAMP} data-faq-stamp='US' />
      <CountryStamp id='faq-hero-stamp-fr' code='FR' ink='deep' rotate={-6} className={FRANCE_STAMP} data-faq-stamp='FR' />
      <Postmark id='faq-postmark' top='TRAVEL' bottom='GUIDE' middle='globe' waves className={`postmark-brown ${GUIDE}`} data-faq-postmark='guide' />
      <Postmark id='faq-postmark-passport' top='PASSPORT' bottom='CONTROL' middle='ship' waves className={`postmark-green ${PASSPORT}`} data-faq-postmark='passport' />
    </>
  );
}

export default FaqPostmarks;
