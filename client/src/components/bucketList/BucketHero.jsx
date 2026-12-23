import React from 'react';
// Assets
import postmarkPicture from '@/assets/bucketList/travel-postmark-640.png';
// Utils
import { heroPictures } from '@/utils/bucketList/bucketHero';
// Components
import CountryStamp from '@/components/common/CountryStamp';
import PrintsHero, { POSTMARK_PLACE } from '@/components/common/PrintsHero';
import Postmark from '@/components/common/Postmark';
// Styles: the page's own
import '@/styles/bucketList.css';

// Its three prints, back to front (20 Dec 2026, the user's wishes: "a third photo under the first
// one a bit smaller then the other 2", then "the third image needs to be over the top of the other
// 2 ... and more centered on phones but not perfecltly centered"): Machu Picchu at the top left (the
// same day, the user's wish: in the dolphins' place),
// the tiger the biggest on the right (the same day, the user's wish: "the tiger in the middle to
// break up the blues"), then in front of both the tandem skydive, the smallest, under the
// first's foot: from lg low on the left, before lg (the prints under the words) nearer the
// middle, a little left of it. Their box taller than two prints' 2:1, so the third has room
const PRINT_PLACES = [
  'left-0 top-0 w-[50%] -rotate-6',
  'right-[4%] top-[6%] w-[60%] rotate-3 lg:top-[7%]',
  'left-[22%] top-[53%] w-[42%] -rotate-2 lg:left-[3%] lg:top-[52%] lg:w-[38%] lg:rotate-3',
];
const PRINTS_BOX = 'aspect-[4/3] lg:aspect-[16/10]';

// A second postmark, red, on the third print's right edge, a little below its top corner, on the
// tiger's print (20 Dec 2026, the user's wish: "another stamp where the red circle is"), on
// whichever layout
const SECOND_MARK = 'postmark-red absolute left-[55%] top-[54%] block h-auto w-[17%] rotate-12 lg:left-[34%] lg:top-[55%] lg:w-[15%]';

// A third, green, on the prints' left side (20 Dec 2026, the user's wish: "a green stamp on the left
// side of the images"), on the page beside the skydive's print, clear of the photos' dark greens,
// which swallow the green ink: from lg across that print's lower left corner, below the words
// beside it; before lg (the prints under the words, the box at the page's edge) inside the box,
// left of that print. Peru's country stamp from the map's loading screen, for Machu Picchu above it
// (22 Dec 2026, the user's wish: "a combination of these country stamps and the little stamps";
// "Adventure awaits" before), taking the cream ink in dark mode (.stamp-cream-in-dark)
// Bigger since 23 Dec 2026, so it holds its own beside the postmarks
const PERU_STAMP = 'stamp-cream-in-dark absolute left-0 top-[57%] block h-auto w-[33%] lg:left-[-6%] lg:top-[69%] lg:w-[22%]';

// A fourth, blue, "Once in a lifetime" with a globe, on the paper under the tiger's foot (23 Dec
// 2026, the user's wish: every page's prints with the daily landmark's mix of stamps), the ink the
// others lack
const LIFETIME_MARK = 'postmark-blue absolute right-[3%] top-[72%] block h-auto w-[24%] -rotate-6 lg:left-[52%] lg:right-auto lg:top-[80%] lg:w-[17%]';

/**
 * The bucket list page's top (16 Dec 2026, the user's design): "One day, someday" between gold
 * lines, the page's one h1 large, a short gold rule and two lines under it; beside it from `lg`
 * (under it before), three photos on deckle-edged prints, tilted, under an airmail postmark, a
 * red "One day, someday" one and Peru's country stamp (the
 * photos utils/bucketList/bucketHero.js `HERO_PHOTOS`, which need no credit, built into the
 * site with the page). The look is components/common/PrintsHero.jsx, which the FAQ's top shares
 * (17 Dec 2026). Its words are the ground's: navy with the darker gold on light mode's paper, as in
 * the user's picture, cream with gold on dark mode's leather (its navy copy, 16 Dec 2026).
 */
function BucketHero({ headingId }) {
  return (
    <PrintsHero
      name='bucket'
      headingId={headingId}
      kicker='One day, someday'
      title='Bucket list'
      lines={['Life is full of extraordinary experiences.', 'Make a list of the ones you want to make your own.']}
      pictures={heroPictures()}
      printPlaces={PRINT_PLACES}
      printsBox={PRINTS_BOX}
      postmark={
        <>
          <HeroPostmark />
          <Postmark id='bucket-postmark-someday' top='ONE DAY' bottom='SOMEDAY' className={SECOND_MARK} data-bucket-postmark-second='' />
          <Postmark id='bucket-postmark-lifetime' top='ONCE IN A' bottom='LIFETIME' middle='globe' className={LIFETIME_MARK} data-bucket-postmark-lifetime='' />
          <CountryStamp id='bucket-hero-stamp-pe' code='PE' ink='green' rotate={-12} className={PERU_STAMP} data-bucket-stamp='PE' />
        </>
      }
    />
  );
}

// The user's own "Travel bucket list" postmark (16 Dec 2026: it replaced one drawn in code): its
// ring and plane, and wavy lines running off to its right, in yellow ink on a transparent ground,
// built into the site with the page (assets/bucketList/travel-postmark-640.png: one ink, so a
// 16-colour PNG, 31 KB, is smaller than a WebP or AVIF of it). Nothing behind it: the print
// shows through the ink, as on a real postmark (the user's wish). Decorative.
function HeroPostmark() {
  return <img src={postmarkPicture} alt='' width={640} height={426} decoding='async' className={`${POSTMARK_PLACE} block h-auto`} data-bucket-postmark='' />;
}

export default BucketHero;
