import React from 'react';
// Components
import Postmark from '@/components/common/Postmark';

// Where each goes in the prints' box (components/common/PrintsHero.jsx PRINT_LAYOUTS[4]: the world
// map top left, a country's map top right, the passport bottom left, the whole world bottom
// right), each its own size and tilt, clear of the passport's own stamps, all inside the hero (the user's report: one over the top
// print ran out over the bar)
const GUIDE = 'absolute bottom-[4%] right-[8%] block h-auto w-[22%]';
const NAME = 'absolute left-[1%] top-[4%] block h-auto w-[12%] -rotate-[8deg]';
const AIR_MAIL = 'absolute right-[3%] top-[5%] block h-auto w-[10%] rotate-12';
const ANSWERED = 'absolute left-[31%] top-[24%] block h-auto w-[19%] -rotate-[6deg]';

/**
 * The FAQ hero's postmarks (components/common/Postmark.jsx), on its prints of the site: the red
 * "Travel guide" with its plane and lines to the right, on the front print's corner (17 Dec 2026,
 * the user's design and wish), then three more (19 Dec 2026, the user's wish: "add some more stamps
 * on the faq hero"), as the countries index's: the site's name with its mountains on the world
 * map's corner, "Air mail" on the country map's, and a red "Questions answered" with its lines to
 * the left on the world map's open sea, clear of the passport's own stamps. Red or brown, letting the prints show through (styles/
 * prints.css; the brown turns gold in dark mode). Decorative, inside the hero's hidden prints.
 */
function FaqPostmarks() {
  return (
    <>
      <Postmark id='faq-postmark-name' top='MY PLANET' bottom='VIEW' middle='mountains' className={`postmark-brown ${NAME}`} data-faq-postmark='name' />
      <Postmark id='faq-postmark-air' top='AIR' bottom='MAIL' className={`postmark-brown ${AIR_MAIL}`} data-faq-postmark='air' />
      <Postmark id='faq-postmark-answered' top='QUESTIONS' bottom='ANSWERED' waves='left' className={`postmark-red ${ANSWERED}`} data-faq-postmark='answered' />
      <Postmark id='faq-postmark' top='TRAVEL' bottom='GUIDE' waves className={`postmark-red ${GUIDE}`} data-faq-postmark='guide' />
    </>
  );
}

export default FaqPostmarks;
