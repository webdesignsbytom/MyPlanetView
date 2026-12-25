import React from 'react';
// Components
import LinedKicker from './LinedKicker';
import GoldSwash from './GoldSwash';
// Utils
import { HERO_TITLE_SIZE_CLASS, heroTitleSizes } from '@/utils/layout/heroTitle';
// Styles
import '@/styles/prints.css';

// How wide what's under the hero is: as wide as it on phones, three quarters of it from xl, in
// the middle (the bucket list's, 16 Dec 2026, the user's wish; the FAQ's, 17 Dec 2026: "the hero is
// one size, the main content is a little smaller"); from lg to xl all of it but 2rem a side (25 Dec
// 2026, the home page's first, the user: "on lg to xl screen sizes we need the home page content to
// take up all the space available", "just a little more x padding", then "all the other pages need
// to match these width changes"; a width, not padding, so a card's own padding stays). The home
// page, the account's (ACCOUNT_WIDTH), the bucket list's cards, the Pricing page's and the daily
// landmark's do the same from lg to xl
export const UNDER_HERO_WIDTH = 'w-full justify-self-center lg:w-[calc(100%-4rem)] xl:w-3/4';

// The room between the parts under the hero, and above the first: About's (21 Dec 2026, the
// user's wish: the daily landmark's parts were closer together than About's, "make the gaps match
// other pages so we are uniform"). For a page whose parts go straight in one grid.
export const UNDER_HERO_GAPS = 'gap-16 pt-6 sm:gap-20 lg:pt-10';

// Where a postmark goes (the page's own, given as `postmark`): over the front print's top corner,
// its lines running off the right
export const POSTMARK_PLACE = 'absolute right-0 top-[-5%] w-[30%]';

// Where each print goes, back to front, by how many there are, and the box round them: two, the
// front one the bigger, on the right; three, two behind and the front one lower in the middle;
// four (the FAQ's, 19 Dec 2026, the user's wish: "i want 4 photos"), two rows of two, each row's
// prints just overlapping, the lower row over the upper and its right one in front
const PRINT_LAYOUTS = {
  2: { box: 'aspect-[2/1]', places: ['left-0 top-0 w-[50%] -rotate-6', 'right-[4%] top-[9%] w-[60%] rotate-3'] },
  3: { box: 'aspect-[8/5]', places: ['left-0 top-[4%] w-[50%] -rotate-6', 'right-0 top-0 w-[50%] rotate-3', 'left-[21%] top-[38%] w-[58%] -rotate-1'] },
  4: {
    box: 'aspect-[16/9]',
    places: [
      'left-[2%] top-[3%] w-[48%] -rotate-6',
      'right-[1%] top-0 w-[50%] rotate-3',
      'left-0 top-[44%] w-[50%] rotate-2',
      'right-[3%] top-[47%] w-[52%] -rotate-2',
    ],
  },
};

// Where the words sit beside the prints from lg (`wordsAt`): level with their top, their middle,
// or a third of the way down the room beside them (the FAQ's, 19 Dec 2026, the user's wish: "the
// text on the faq page hero needs to come down a 1/3"): the words in the middle row of three,
// the room above one share and below two
const WORDS_AT = {
  top: { header: 'items-start', column: '' },
  middle: { header: 'items-center', column: '' },
  third: { header: 'items-start', column: 'lg:row-start-2' },
};

// A print either side of the words (`printsAt` 'sides'), left then right: tilted apart, the right
// a little lower, as two photos dropped on a desk. Under the words (before lg) side by side with no
// gap, each 4% wider than its half and reaching into the other's, so they overlap slightly (19 Dec
// 2026, the user's wish: "Need to make sure the photos overlap slightly")
const SIDE_PRINTS = [
  'w-[104%] -rotate-6 lg:col-start-1 lg:w-full',
  '-ml-[4%] w-[104%] rotate-[5deg] lg:col-start-3 lg:ml-0 lg:w-full lg:translate-y-[8%]',
];

// Three smaller prints either side (six `pictures`, the left side's three from the top, then the
// right side's; the daily landmark's, 21 Dec 2026, the user's wish: "3 smaller images on each side
// of the text"): from sm each side a box with its three stepping down it in a zigzag, tilted
// apart, the middle one, nearest the words, the biggest and in front of the other two (the same
// day, the user's wish: "make the middle images bigger"); the right side's the left's turned round.
// Under the words (sm to lg) the two boxes side by side
const SIDE_CLUSTERS = {
  left: ['sm:left-0 sm:top-0 sm:w-[62%] sm:-rotate-6', 'z-10 sm:right-0 sm:top-[25%] sm:w-[78%] sm:rotate-[4deg]', 'sm:left-[4%] sm:top-[64%] sm:w-[60%] sm:-rotate-2'],
  right: ['sm:right-0 sm:top-[1%] sm:w-[62%] sm:rotate-6', 'sm:z-10 sm:left-0 sm:top-[27%] sm:w-[78%] sm:-rotate-[4deg]', 'sm:right-[4%] sm:top-[65%] sm:w-[60%] sm:rotate-3'],
};
// On a phone (below sm) five of the six in one box under the words, laid out from its middle (the
// same day, the user's wish: "on small screens i think we will need just 5 images and arranged from
// the center"): the left side's middle print the biggest, in the middle and in front, the others
// in the corners round it, each tilted outwards; the left side's bottom one left out. By picture,
// as `pictures` come
const PHONE_FIVE = [
  'max-sm:left-0 max-sm:top-0 max-sm:w-[46%] max-sm:-rotate-6',
  'max-sm:left-[19%] max-sm:top-[26%] max-sm:w-[62%] max-sm:rotate-1',
  'max-sm:hidden',
  'max-sm:right-0 max-sm:top-[2%] max-sm:w-[46%] max-sm:rotate-6',
  'max-sm:bottom-[1%] max-sm:left-[1%] max-sm:w-[46%] max-sm:rotate-3',
  'max-sm:bottom-0 max-sm:right-[1%] max-sm:w-[46%] max-sm:-rotate-3',
];
// The one a phone leaves out
const PHONE_LEFT_OUT = 2;
// Each side's box from sm; on a phone it steps aside (`contents`), so its prints and stamps are
// placed in the one box round them all
const CLUSTER_BOX = { left: 'lg:col-start-1 lg:justify-self-end', right: 'lg:col-start-3 lg:justify-self-start' };
// How wide each is drawn: from lg about 260px beside the words (the middle ones 330px), from sm
// under a third of the screen; on a phone the middle one 62% of it, the corners' 46%
const CLUSTER_PRINT_SIZES = [
  '(min-width: 1024px) 260px, (min-width: 640px) 30vw, 46vw',
  '(min-width: 1024px) 330px, (min-width: 640px) 36vw, 62vw',
  '(min-width: 1024px) 260px, (min-width: 640px) 30vw, 46vw',
  '(min-width: 1024px) 260px, (min-width: 640px) 30vw, 46vw',
  '(min-width: 1024px) 330px, (min-width: 640px) 36vw, 46vw',
  '(min-width: 1024px) 260px, (min-width: 640px) 30vw, 46vw',
];

// Two prints either side (four `pictures`, the left side's two from the top, then the right
// side's; Vs mode's, 21 Dec 2026, the user's wish: "make it 4 images in both"): from sm each side a
// square box, the top print out towards the page's edge and the lower one nearer the words, in
// front and a little bigger, just overlapping its corner; the right side's the left's turned round.
// Under the words (sm to lg) the two boxes side by side
const SIDE_PAIRS = {
  left: ['sm:left-0 sm:top-0 sm:w-[72%] sm:-rotate-6', 'z-10 sm:right-0 sm:top-[45%] sm:w-[76%] sm:rotate-3'],
  right: ['sm:right-0 sm:top-[2%] sm:w-[72%] sm:rotate-6', 'z-10 sm:left-0 sm:top-[47%] sm:w-[76%] sm:-rotate-3'],
};
// On a phone (below sm) the four in one box under the words, two rows of two as the FAQ's (the
// lower row over the upper, each row's prints just overlapping): the two sides' top prints the top
// row, their lower ones the bottom row. By picture, as `pictures` come
const PHONE_FOUR = [
  'max-sm:left-0 max-sm:top-0 max-sm:w-[50%] max-sm:-rotate-6',
  'max-sm:left-[2%] max-sm:top-[46%] max-sm:w-[50%] max-sm:rotate-2',
  'max-sm:right-0 max-sm:top-[3%] max-sm:w-[50%] max-sm:rotate-3',
  'max-sm:right-[1%] max-sm:top-[49%] max-sm:w-[52%] max-sm:-rotate-2',
];
// How wide each is drawn: from lg about 320px beside the words, from sm about a third of the
// screen, on a phone half of it
const PAIR_PRINT_SIZES = '(min-width: 1024px) 340px, (min-width: 640px) 36vw, 52vw';

// The sides' layouts by how many pictures there are: how many a side, their places from sm and on a
// phone, each side's box, the phone's one box, how wide each is drawn and the one a phone leaves out
const SIDE_GROUPS = {
  4: {
    perSide: 2,
    places: SIDE_PAIRS,
    phone: PHONE_FOUR,
    box: 'aspect-square max-w-[28rem]',
    phoneBox: 'max-sm:aspect-[8/5]',
    sizes: () => PAIR_PRINT_SIZES,
    leftOut: null,
  },
  6: {
    perSide: 3,
    places: SIDE_CLUSTERS,
    phone: PHONE_FIVE,
    box: 'aspect-[5/6] max-w-[26rem]',
    phoneBox: 'max-sm:aspect-[10/9]',
    sizes: (at) => CLUSTER_PRINT_SIZES[at],
    leftOut: PHONE_LEFT_OUT,
  },
};

// The h1: a page's own name, large on one line from sm (the bucket list's), or a name of someone's
// own (a map's, the passport's), smaller and wrapping, never wider than the page. Its usual size by
// width in rem, drawn smaller where its widest word (on one line, the whole title) wouldn't fit
// its line (utils/layout/heroTitle.js; 20 Dec 2026, the user's wish: no word ever split in a hero);
// a name someone wrote never under 1.5rem, past which a word too long for any phone wraps
const TITLE_SIZES = {
  large: { className: 'sm:whitespace-nowrap', fit: { sizes: { xs: 3.25, sm: 4.5, lg: 4.5, xl: 6 }, wholeFrom: 'sm' } },
  own: { className: 'max-w-full text-balance break-words', fit: { sizes: { xs: 2.25, sm: 3.75, lg: 3.75, xl: 4.5 }, floor: 1.5 } },
};

// The photos' shape on their prints
const PHOTO_ASPECTS = { '3/2': 'aspect-[3/2]', '2/1': 'aspect-[2/1]' };

// How wide a print is drawn: at most about 560px beside the words from lg, else up to 60% of
// the screen
const PRINT_SIZES = '(min-width: 1024px) 560px, 60vw';

/**
 * A page's top in the bucket list's look (16 Dec 2026, the user's design; the FAQ's too, 17 Dec
 * 2026, the user's wish: "using the hero style and background colour from the bucket list page"):
 * the `kicker` between gold lines, the page's one h1 (`title`) large, a gold swash (GoldSwash:
 * About's curved underline, 17 Dec 2026, the user's wish, "use that on the other pages from now
 * on") and its `lines` under it, each on a line of its own (the paragraph `linesId`); beside it
 * from `lg` (under it before), two, three or four photos on deckle-edged prints, tilted (`pictures`,
 * front first, each utils/layout/heroPrints.js `printPicture`; `photoAspect` their shape, '3/2'
 * or '2/1'), under the page's `postmark` (the bucket list's placed with POSTMARK_PLACE). It
 * stands on the page's ground, so its colours are the ground's (17 Dec 2026, light and dark
 * mode): navy words and the darker gold on the paper, cream words, a gold-cream h1 and gold on
 * the leather. `wordsAt` puts the words level with the prints' 'middle' (the bucket list's), their
 * 'top', or a 'third' of the way down beside them (the FAQ's, 19 Dec 2026, the user's wish). `printsAt` 'sides' (Vs mode's, 19 Dec
 * 2026, the user's wish: "like the bucket list page, but with text in the center and a image
 * either side") puts the words in the middle, centred, and the first two prints either side of
 * them from `lg`, under them side by side before (a comparison's own title with `titleSize` 'own', 21
 * Dec 2026); with six `pictures`, three smaller ones either side from `sm` (the daily landmark's, 21
 * Dec 2026, SIDE_CLUSTERS), each side's own stamps (`sidePostmarks`, `{ left, right }`) placed in
 * its box, so they stay on their prints; on a phone five of them laid out from the middle of one
 * box (PHONE_FIVE), where each stamp needs a `max-sm:` place of its own in that box, and a z-index
 * over the prints' (the middle print is `z-10`). Four `pictures` are two either side the same way
 * (Vs mode's, 21 Dec 2026, SIDE_PAIRS), on a phone two rows of two in one box (PHONE_FOUR), the
 * lower prints `z-10`. `titleSize` 'own' sets a title of someone's
 * own smaller (the passport's map name, 19 Dec 2026); `children` go under the lines (the
 * passport's "Switch passport" and its links, the user's wish: "with the drop down menu in the
 * hero"). A page may lay its prints out its own way: `printPlaces`, a class per print (back to
 * front, as PRINT_LAYOUTS' places), and `printsBox`, the prints' box (the bucket list's three, 20
 * Dec 2026). `centredOnPhones` centres the words below sm, where they stand alone over the prints
 * (the FAQ's, 20 Dec 2026, the user's wish: "On phones the faq hero might as well have centered
 * text"). `name` names its data-* attributes (data-<name>-hero, -prints, -print), so each page's
 * tests find their own. `trail` goes over the kicker (the month pages' Breadcrumbs, 21 Dec 2026,
 * as a country guide's top has them).
 */
function PrintsHero({
  name,
  headingId,
  kicker,
  title,
  titleSize = 'large',
  lines,
  linesId,
  pictures,
  postmark,
  sidePostmarks = null,
  photoAspect = '3/2',
  wordsAt = 'middle',
  printsAt = 'right',
  printPlaces = null,
  printsBox = null,
  centredOnPhones = false,
  trail = null,
  children = null,
}) {
  if (printsAt === 'sides') return <SidesHero {...{ name, headingId, kicker, title, titleSize, lines, linesId, pictures, postmark, sidePostmarks, photoAspect }} />;
  const layout = printPlaces ? { box: printsBox || PRINT_LAYOUTS[2].box, places: printPlaces } : PRINT_LAYOUTS[pictures.length] || PRINT_LAYOUTS[2];
  // Drawn back to front, so the front one is over the others
  const drawn = [...pictures].reverse();
  const at = WORDS_AT[wordsAt] || WORDS_AT.middle;
  const size = TITLE_SIZES[titleSize] || TITLE_SIZES.large;
  const align = centredOnPhones ? 'justify-items-center text-center sm:justify-items-start sm:text-start' : 'justify-items-start';
  const words = (
    // In from the page's edge as a card's words are, below lg (ground-inset)
    <div className={`ground-inset grid min-w-0 ${align} gap-5 lg:gap-6 ${at.column}`} data-words-align={centredOnPhones ? 'centred-on-phones' : 'start'}>
      {trail}
      <LinedKicker line='bg-ground-gold'>{kicker}</LinedKicker>
      <h1
        id={headingId}
        className={`${HERO_TITLE_SIZE_CLASS} ${size.className} font-bold leading-none text-ground-title focus:outline-none`}
        style={heroTitleSizes(title, { ...size.fit, line: 'column' })}
      >
        {title}
      </h1>
      <GoldSwash className='h-4 w-48 text-ground-gold sm:w-60' />
      <p id={linesId} className='text-xl leading-snug sm:text-2xl xl:text-[1.75rem]'>
        {lines.map((text, index) => (
          <React.Fragment key={text}>
            {index ? ' ' : null}
            <span className='block'>{text}</span>
          </React.Fragment>
        ))}
      </p>
      {children}
    </div>
  );
  return (
    <header
      {...{ [`data-${name}-hero`]: '' }}
      className={`grid ${at.header} gap-8 pb-2 text-ground-ink lg:grid-cols-[minmax(0,0.85fr)_minmax(0,1.15fr)] lg:gap-12 lg:pl-12`}
    >
      {wordsAt === 'third' ? (
        // As tall as the prints from lg, the words in its middle row
        <div className='grid min-w-0 lg:grid-rows-[1fr_auto_2fr] lg:self-stretch' data-words-at='third'>
          {words}
        </div>
      ) : (
        words
      )}
      {/* The prints and the postmark, laid out as the designs' */}
      <div aria-hidden='true' className={`relative ${layout.box} w-full max-w-xl justify-self-center lg:max-w-none`} {...{ [`data-${name}-prints`]: '' }}>
        {drawn.map((picture, index) => (
          <HeroPrint key={picture.key} name={name} picture={picture} photoAspect={photoAspect} className={layout.places[index]} />
        ))}
        {postmark}
      </div>
    </header>
  );
}

// The words in the middle with a print either side: from lg three columns, the words in the middle
// one and the prints in the outer two of the same row, through a subgrid (the prints' box over the
// whole row, see-through to presses, so the words stay selectable); before lg the words, then the
// two prints side by side under them
function SidesHero({ name, headingId, kicker, title, titleSize, lines, linesId, pictures, postmark, sidePostmarks, photoAspect }) {
  const [left, right] = pictures;
  // Four or six: a box of prints either side (SIDE_GROUPS); else one print each side
  const group = SIDE_GROUPS[pictures.length] || null;
  // A name of someone's own (a comparison's, 21 Dec 2026) wraps in the middle column
  const own = titleSize === 'own';
  return (
    <header
      {...{ [`data-${name}-hero`]: '' }}
      className='grid grid-cols-[minmax(0,1fr)] items-center gap-10 pb-2 text-ground-ink lg:grid-cols-[minmax(0,1fr)_minmax(min-content,1.15fr)_minmax(0,1fr)] lg:gap-x-10 lg:pt-6 xl:gap-x-14'
    >
      <div className='ground-inset grid justify-items-center gap-5 text-center lg:col-start-2 lg:row-start-1 lg:gap-6'>
        <LinedKicker line='bg-ground-gold'>{kicker}</LinedKicker>
        <h1
          id={headingId}
          className={`${HERO_TITLE_SIZE_CLASS} ${own ? TITLE_SIZES.own.className : 'sm:whitespace-nowrap'} font-bold leading-none text-ground-title focus:outline-none`}
          style={heroTitleSizes(title, own ? { ...TITLE_SIZES.own.fit, line: 'middle' } : TITLE_SIZES.large.fit)}
        >
          {title}
        </h1>
        <GoldSwash className='h-4 w-48 text-ground-gold sm:w-60' />
        <p id={linesId} className='max-w-2xl text-balance text-lg leading-snug sm:text-xl xl:text-2xl'>
          {lines.map((text, index) => (
            <React.Fragment key={text}>
              {index ? ' ' : null}
              <span className='block'>{text}</span>
            </React.Fragment>
          ))}
        </p>
      </div>
      <div
        aria-hidden='true'
        {...{ [`data-${name}-prints`]: '' }}
        className={`pointer-events-none relative grid grid-cols-2 items-center gap-0 px-2 sm:px-10 lg:col-span-3 lg:col-start-1 lg:row-start-1 lg:grid-cols-subgrid lg:gap-12 lg:px-0 ${
          // On a phone one box of them all, with room under it for the stamps hanging off its foot
          group ? `max-sm:mb-10 max-sm:block ${group.phoneBox} max-sm:w-full max-sm:max-w-md max-sm:justify-self-center max-sm:px-0` : ''
        }`}
      >
        {group
          ? [
              ['left', 0],
              ['right', group.perSide],
            ].map(([side, first]) => (
              <div
                key={side}
                className={`relative ${group.box} w-full justify-self-center max-sm:contents ${CLUSTER_BOX[side]}`}
                {...{ [`data-${name}-side`]: side }}
              >
                {pictures.slice(first, first + group.perSide).map((picture, index) => (
                  <HeroPrint
                    key={picture.key}
                    name={name}
                    picture={picture}
                    photoAspect={photoAspect}
                    className={`${group.phone[first + index]} ${group.places[side][index]}`}
                    sizes={group.sizes(first + index)}
                    // Not fetched on a phone, where it isn't shown
                    lazy={first + index === group.leftOut}
                  />
                ))}
                {sidePostmarks?.[side] ?? null}
              </div>
            ))
          : [left, right]
              .filter(Boolean)
              .map((picture, index) => (
                <HeroPrint key={picture.key} name={name} picture={picture} photoAspect={photoAspect} position='relative' className={SIDE_PRINTS[index]} />
              ))}
        {postmark}
      </div>
    </header>
  );
}

// One print: the photo on an off-white card with a deckle edge (styles/prints.css), its shadow on
// the element round it, as a mask clips one. Placed by its class (`position` 'absolute', or
// 'relative' for one in the flow); About lays out its own
export function HeroPrint({ name, picture, photoAspect, className, position = 'absolute', lazy = false, sizes = PRINT_SIZES }) {
  return (
    <div className={`deckle-shadow ${position} ${className}`} {...{ [`data-${name}-print`]: picture.key }}>
      <div className='deckle-print deckle-print-hero'>
        <div className={`${PHOTO_ASPECTS[photoAspect] || PHOTO_ASPECTS['3/2']} overflow-hidden bg-atlas-deep`}>
          {/* Filling the frame, so a photo of another shape is cropped to it (the month pages' guide
              photos, 21 Dec 2026), never leaving a strip of the frame's navy */}
          <picture className='block size-full'>
            <source type='image/avif' srcSet={picture.avif} sizes={sizes} />
            <img src={picture.src} srcSet={picture.webp} sizes={sizes} alt='' decoding='async' loading={lazy ? 'lazy' : undefined} className='block size-full object-cover' />
          </picture>
        </div>
      </div>
    </div>
  );
}

export default PrintsHero;
