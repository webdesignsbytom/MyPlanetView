import React from 'react';
// Components
import GoldSwash from './GoldSwash';
import LinedKicker from './LinedKicker';
import { HeroPrint } from './PrintsHero';

// Where each print goes, left then right: from sm side by side, tilted apart, just touching in
// the middle, room at the bottom left for a postmark, mostly on the paper, as a dark photo hid
// its ink; on phones bigger and staggered, the postmarks on the paper beside them
const PRINT_PLACES = [
  'left-0 top-[4%] w-[58%] -rotate-[5deg] sm:left-[9%] sm:top-[8%] sm:w-[44%]',
  'right-0 top-[34%] w-[58%] rotate-[4deg] sm:right-[3%] sm:top-[2%] sm:w-[45%]',
];

// Three (the challenges pages', 19 Dec 2026, the user's wish: "i want 3 photos"), left to right:
// from sm in a row, tilted apart, the middle one a little higher and over the other two, each
// just overlapping the next; on phones two side by side and the middle one lower, between them,
// its top over both their feet (19 Dec 2026, the user's wish: "Need to make sure the photos overlap
// slightly": it hung just clear of the left one). The box is taller on phones and wider from sm, so
// all three keep About's size. The postmarks keep their places: one on the left print's bottom
// corner, one on the right print's top corner
const THREE_PRINT_PLACES = [
  'left-0 top-[2%] w-[54%] -rotate-[5deg] sm:left-[5%] sm:top-[12%] sm:w-[35%] sm:-rotate-6',
  'left-[22%] top-[41%] w-[56%] -rotate-1 sm:left-[33%] sm:top-[2%] sm:w-[36%] sm:rotate-2',
  'right-0 top-[6%] w-[54%] rotate-[4deg] sm:right-[1%] sm:top-[14%] sm:w-[35%] sm:rotate-[5deg]',
];

// The prints' box by how many there are: three's wider, and taller on phones
const PRINTS_BOX = {
  2: 'aspect-[4/3] max-w-5xl sm:aspect-[5/2]',
  3: 'aspect-[6/5] max-w-6xl sm:aspect-[5/2]',
};

// Where its postmarks go, inside the prints' box: one on the left one's bottom corner, one on
// the right one's top corner (About's, 17 Dec 2026)
export const HERO_POSTMARK_LEFT = 'absolute bottom-0 left-[2%] block h-auto w-[18%] sm:left-0 sm:w-[12%]';
export const HERO_POSTMARK_RIGHT = 'absolute right-0 top-0 block h-auto w-[30%] sm:w-[22%]';

// The h1's size: a page's name large (About's), a long one-word name as large but never wider
// than a phone ("Challenges" ran off a 390px screen at 3.25rem), or a longer title of someone's
// own smaller
const TITLE_SIZES = {
  large: 'text-[3.25rem] sm:text-7xl xl:text-8xl',
  wide: 'text-[min(3.25rem,11vw)] sm:text-7xl xl:text-8xl',
  medium: 'text-4xl sm:text-6xl xl:text-7xl',
};

/**
 * A page's top in the middle (About's, 17 Dec 2026, the user's design; the challenges pages', 19
 * Dec 2026, the user's wish: "a header like about"): the `kicker` between gold lines, the page's
 * one h1 (`title`, in capitals), a gold swash, a `tagline` in large italics and the `intro` under
 * it (`introId`, the page's description), then two or three photos on deckle-edged prints side by
 * side (`pictures`, left to right, each utils/layout/heroPrints.js `printPicture`; PrintsHero's
 * HeroPrint; three in THREE_PRINT_PLACES, the middle one in front) with the page's `postmarks`
 * over them (placed with HERO_POSTMARK_LEFT and _RIGHT).
 * A page may lay its prints out its own way: `printPlaces`, a class per print (left to right, as
 * the places above), and `printsBox`, the prints' box (the country guides' index scatters its three,
 * 19 Dec 2026, the user's wish: "dont use this shape have them random layout").
 * It stands on the page's ground, so its words are the ground's (navy on light mode's paper,
 * cream on dark mode's leather). `name` names its data-* attributes (data-<name>-hero, -prints,
 * -print), so each page's tests find their own; `className` adds to the header's.
 */
function PageHero({ name, headingId, kicker, title, titleSize = 'large', tagline, intro, introId, pictures = [], postmarks = null, printPlaces = null, printsBox = null, className = '' }) {
  const three = pictures.length >= 3;
  const shown = three ? pictures.slice(0, 3) : pictures.slice(0, 2);
  const places = printPlaces || (three ? THREE_PRINT_PLACES : PRINT_PLACES);
  // Drawn so the middle of three is over the other two
  const drawn = three ? [0, 2, 1] : [0, 1];
  return (
    // One column never wider than the page, so a title of someone's own with a long word wraps
    // it rather than widening the page. Its words in from the page's edge as a card's are below lg
    // (ground-inset)
    <header {...{ [`data-${name}-hero`]: '' }} className={`grid grid-cols-[minmax(0,1fr)] justify-items-center gap-5 pb-2 text-center text-ground-ink ${className}`}>
      <LinedKicker>{kicker}</LinedKicker>
      <h1
        id={headingId}
        className={`${TITLE_SIZES[titleSize] || TITLE_SIZES.large} ground-inset max-w-full text-balance break-words font-bold uppercase leading-none tracking-wide focus:outline-none`}
      >
        {title}
      </h1>
      <GoldSwash className='h-4 w-48 text-ground-gold sm:w-64' />
      {tagline ? <p className='ground-inset max-w-4xl text-2xl font-bold italic leading-snug sm:text-3xl'>{tagline}</p> : null}
      {intro ? (
        <p id={introId} className='ground-inset max-w-3xl text-lg italic leading-relaxed text-ground-muted sm:text-xl'>
          {intro}
        </p>
      ) : null}
      {shown.length >= 2 ? (
        <div aria-hidden='true' {...{ [`data-${name}-prints`]: '' }} className={`relative w-full ${printsBox || PRINTS_BOX[shown.length]}`}>
          {drawn.map((at) => (
            <HeroPrint key={shown[at].key} name={name} picture={shown[at]} photoAspect='3/2' className={places[at]} />
          ))}
          {postmarks}
        </div>
      ) : null}
    </header>
  );
}

export default PageHero;
