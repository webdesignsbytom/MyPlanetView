import React from 'react';
// Components
import GoldSwash from './GoldSwash';
import LinedKicker from './LinedKicker';
import { HeroPrint } from './PrintsHero';
// Utils
import { HERO_TITLE_SIZE_CLASS, heroTitleSizes } from '@/utils/layout/heroTitle';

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

// Four (the challenges pages', 20 Dec 2026, the user's wish: "i need a 4th image in the row"),
// left to right: from sm in a row, tilted one way then the other, the middle two a little higher,
// each just overlapping the next; on phones two rows of two, staggered, the second row's tops over
// the first's feet, its two the other way round (the fourth on the left, the third on the right;
// the same day, the user's wish: "on small screens swap the bottom 2 images around"; the second
// row raised so its tops overlap the first's feet, as the phone hero test wants, and the box as
// much shorter, so nothing moved but the overlap). The
// postmarks keep their places: one on the left print's foot, one on the right print's top corner
const FOUR_PRINT_PLACES = [
  'left-0 top-[2%] w-[54%] -rotate-[5deg] sm:left-[1%] sm:top-[16%] sm:w-[28%] sm:-rotate-6',
  'right-0 top-[8.5%] w-[54%] rotate-[4deg] sm:left-[25%] sm:right-auto sm:top-[4%] sm:w-[28%] sm:rotate-2',
  'right-0 top-[44.5%] w-[54%] -rotate-[3deg] sm:left-[48%] sm:right-auto sm:top-[8%] sm:w-[28%] sm:-rotate-2',
  'left-[2%] top-[38.5%] w-[54%] rotate-[3deg] sm:left-auto sm:right-[1%] sm:top-[18%] sm:w-[28%] sm:rotate-[5deg]',
];

// The prints' box by how many there are: three's wider, and taller on phones; four's wider still
const PRINTS_BOX = {
  2: 'aspect-[4/3] max-w-5xl sm:aspect-[5/2]',
  3: 'aspect-[6/5] max-w-6xl sm:aspect-[5/2]',
  4: 'aspect-[50/47] max-w-7xl sm:aspect-[3/1]',
};

// The order they're drawn in, so the later ones lie over the earlier: the middle of three over
// the other two; of four, the outer two first, then the third, then the second over all
const DRAWN = { 2: [0, 1], 3: [0, 2, 1], 4: [0, 3, 2, 1] };
// Each count's places
const PLACES = { 2: PRINT_PLACES, 3: THREE_PRINT_PLACES, 4: FOUR_PRINT_PLACES };

// Where its postmarks go, inside the prints' box: one on the left one's bottom corner, one on
// the right one's top corner (About's, 17 Dec 2026)
export const HERO_POSTMARK_LEFT = 'absolute bottom-0 left-[2%] block h-auto w-[18%] sm:left-0 sm:w-[12%]';
export const HERO_POSTMARK_RIGHT = 'absolute right-0 top-0 block h-auto w-[30%] sm:w-[22%]';
// The same from sm, but on phones each moved in diagonally, towards the two prints (About's and
// Pricing's, 20 Dec 2026, the user's wishes: "move these stamps in diagonally to be closer to the
// images"): the left one up and right, just under the left print's foot, the right one down and
// left, just over the right print's top, both still on the paper
export const HERO_POSTMARK_LEFT_INWARD = 'absolute bottom-[17%] left-[13%] block h-auto w-[18%] sm:bottom-0 sm:left-0 sm:w-[12%]';
export const HERO_POSTMARK_RIGHT_INWARD = 'absolute right-[7%] top-[8%] block h-auto w-[30%] sm:right-0 sm:top-0 sm:w-[22%]';
// One more for two prints (Pricing's, 20 Dec 2026, the user's wish: "need 2 more stamps"): across
// the two prints' feet where they meet (on a phone, where they're staggered, mostly on the paper
// under the right print's foot)
export const HERO_POSTMARK_FEET = 'absolute bottom-0 left-[44%] block h-auto w-[17%] rotate-[8deg] sm:bottom-[1%] sm:left-[47%] sm:w-[10%]';
// About's other three round two prints (20 Dec 2026, the user's wishes), which the challenges
// page's two prints above "How challenges work" share (21 Dec 2026, the user's wish: "just like
// the about page hero, with the stamps"), with the left one HERO_POSTMARK_LEFT_INWARD:
// The right one as HERO_POSTMARK_RIGHT_INWARD, but on a phone a little lower, further over the
// right print's top ("move travel stories a little lower on phones"); from sm the same
export const HERO_POSTMARK_RIGHT_LOWER = 'absolute right-[7%] top-[14%] block h-auto w-[30%] sm:right-0 sm:top-0 sm:w-[22%]';
// One across the two prints' feet, its ring in the middle of the box, its wavy lines running off
// to the right ("in the center and with wavy lines", then "25% bigger"): the lines make it half as
// wide again, so the ring is its first third, which the translate puts on the middle
export const HERO_POSTMARK_MIDDLE = 'absolute bottom-0 left-1/2 block h-auto w-[30%] -translate-x-1/3 rotate-6 sm:bottom-[1%] sm:w-[19%]';
// One over the left print's top edge, half way across it, its wavy lines running off to the left
// ("further right to half way across the image. put wavy lines on the left"): its ring the last two
// thirds of its width, put on the print's middle by the translate (the left print: from sm 9% in
// and 44% wide, its middle at 31%; on a phone at the left, 58% wide, its middle at 29%, half above
// its top edge)
export const HERO_POSTMARK_ACROSS = 'absolute left-[29%] top-[-6%] block h-auto w-[24%] -translate-x-2/3 -rotate-12 sm:left-[31%] sm:top-[1%] sm:w-[15%]';

// The h1's usual size by width, in rem: a page's name large (About's), or a longer title of
// someone's own smaller ('medium', a challenge's name). Either is drawn smaller where its widest
// word wouldn't fit its line whole (utils/layout/heroTitle.js; 20 Dec 2026, the user's report:
// "CHALLENGES" broke as "CHALLENGE / S" on a phone), so 'wide', once a long one-word name's own
// size, is 'large'. A name someone wrote is never drawn under 1.5rem: past that, a word too long
// for any phone wraps
const TITLE_SIZES = {
  large: { sizes: { xs: 3.25, sm: 4.5, lg: 4.5, xl: 6 } },
  wide: { sizes: { xs: 3.25, sm: 4.5, lg: 4.5, xl: 6 } },
  medium: { sizes: { xs: 2.25, sm: 3.75, lg: 3.75, xl: 4.5 }, floor: 1.5 },
};

/**
 * A page's top in the middle (About's, 17 Dec 2026, the user's design; the challenges pages', 19
 * Dec 2026, the user's wish: "a header like about"): the `kicker` between gold lines, the page's
 * one h1 (`title`, in capitals), a gold swash, a `tagline` in large italics and the `intro` under
 * it (`introId`, the page's description), then two to four photos on deckle-edged prints side by
 * side (`pictures`, left to right, each utils/layout/heroPrints.js `printPicture`; PrintsHero's
 * HeroPrint; three in THREE_PRINT_PLACES, the middle one in front; four in FOUR_PRINT_PLACES, the
 * challenges pages') with the page's `postmarks`
 * over them (placed with HERO_POSTMARK_LEFT and _RIGHT).
 * A page may lay its prints out its own way: `printPlaces`, a class per print (left to right, as
 * the places above), and `printsBox`, the prints' box (the country guides' index scatters its three,
 * 19 Dec 2026, the user's wish: "dont use this shape have them random layout").
 * It stands on the page's ground, so its words are the ground's (navy on light mode's paper,
 * cream on dark mode's leather). `name` names its data-* attributes (data-<name>-hero, -prints,
 * -print), so each page's tests find their own; `className` adds to the header's.
 */
function PageHero({ name, headingId, kicker, title, titleSize = 'large', tagline, intro, introId, pictures = [], postmarks = null, printPlaces = null, printsBox = null, className = '' }) {
  const fit = TITLE_SIZES[titleSize] || TITLE_SIZES.large;
  return (
    // One column never wider than the page, so a title of someone's own with a long word wraps
    // it rather than widening the page. Its words in from the page's edge as a card's are below lg
    // (ground-inset)
    <header {...{ [`data-${name}-hero`]: '' }} className={`grid grid-cols-[minmax(0,1fr)] justify-items-center gap-5 pb-2 text-center text-ground-ink ${className}`}>
      <LinedKicker>{kicker}</LinedKicker>
      <h1
        id={headingId}
        className={`${HERO_TITLE_SIZE_CLASS} ground-inset max-w-full text-balance font-bold uppercase leading-none tracking-wide focus:outline-none ${fit.floor ? 'break-words' : ''}`}
        style={heroTitleSizes(title, { ...fit, capitals: true, tracking: 0.025 })}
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
      <HeroPrintsRow name={name} pictures={pictures} postmarks={postmarks} printPlaces={printPlaces} printsBox={printsBox} />
    </header>
  );
}

/**
 * Two to four photos on deckle-edged prints side by side, as a page's top lays them (PageHero's;
 * and the Pricing page's three between the gifts and what every plan includes, 20 Dec 2026, the
 * user's wish: "in the layout the same as" the challenges pages'): `pictures` left to right, each
 * utils/layout/heroPrints.js `printPicture`, three in THREE_PRINT_PLACES with the middle one over
 * the other two, four in FOUR_PRINT_PLACES; `postmarks` over them (placed with HERO_POSTMARK_LEFT and _RIGHT); a page's own
 * layout with `printPlaces` and `printsBox`; `lazy` for prints well down a page, fetched only as
 * they near the screen. Hidden from screen readers, as they're only pictures. `name` names its
 * data-* attributes (data-<name>-prints, -print); `className` adds to its box's. Nothing with
 * fewer than two pictures.
 */
export function HeroPrintsRow({ name, pictures = [], postmarks = null, printPlaces = null, printsBox = null, lazy = false, className = '' }) {
  const shown = pictures.slice(0, 4);
  if (shown.length < 2) return null;
  const places = printPlaces || PLACES[shown.length];
  const drawn = DRAWN[shown.length];
  const box = ['relative w-full', printsBox || PRINTS_BOX[shown.length], className].filter(Boolean).join(' ');
  return (
    <div aria-hidden='true' {...{ [`data-${name}-prints`]: '' }} className={box}>
      {drawn.map((at) => (
        <HeroPrint key={shown[at].key} name={name} picture={shown[at]} photoAspect='3/2' className={places[at]} lazy={lazy} />
      ))}
      {postmarks}
    </div>
  );
}

export default PageHero;
