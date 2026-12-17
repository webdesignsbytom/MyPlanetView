import React from 'react';
// Components
import LinedKicker from './LinedKicker';
import GoldSwash from './GoldSwash';
// Styles
import '@/styles/prints.css';

// How wide what's under the hero is: as wide as it on phones, three quarters of it from lg, in
// the middle (the bucket list's, 16 Dec 2026, the user's wish; the FAQ's, 17 Dec 2026: "the hero is
// one size, the main content is a little smaller")
export const UNDER_HERO_WIDTH = 'w-full justify-self-center lg:w-3/4';

// Where a postmark goes (the page's own, given as `postmark`): over the front print's top corner,
// its lines running off the right
export const POSTMARK_PLACE = 'absolute right-0 top-[-5%] w-[30%]';

// Where each print goes, back to front, by how many there are, and the box round them: two, the
// front one the bigger, on the right; three, two behind and the front one lower in the middle
const PRINT_LAYOUTS = {
  2: { box: 'aspect-[2/1]', places: ['left-0 top-0 w-[50%] -rotate-6', 'right-[4%] top-[9%] w-[60%] rotate-3'] },
  3: { box: 'aspect-[8/5]', places: ['left-0 top-[4%] w-[50%] -rotate-6', 'right-0 top-0 w-[50%] rotate-3', 'left-[21%] top-[38%] w-[58%] -rotate-1'] },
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
 * from `lg` (under it before), two or three photos on deckle-edged prints, tilted (`pictures`,
 * front first, each utils/layout/heroPrints.js `printPicture`; `photoAspect` their shape, '3/2'
 * or '2/1'), under the page's `postmark` (the bucket list's placed with POSTMARK_PLACE). It
 * stands on the page's ground, so its colours are the ground's (17 Dec 2026, light and dark
 * mode): navy words and the darker gold on the paper, cream words, a gold-cream h1 and gold on
 * the leather. `wordsAt` puts the words level with the prints' 'middle' (the bucket list's) or
 * their 'top' (the FAQ's, 17 Dec 2026, the user's wish). `name` names its data-* attributes
 * (data-<name>-hero, -prints, -print), so each page's tests find their own.
 */
function PrintsHero({ name, headingId, kicker, title, lines, linesId, pictures, postmark, photoAspect = '3/2', wordsAt = 'middle' }) {
  const layout = PRINT_LAYOUTS[pictures.length] || PRINT_LAYOUTS[2];
  // Drawn back to front, so the front one is over the others
  const drawn = [...pictures].reverse();
  return (
    <header
      {...{ [`data-${name}-hero`]: '' }}
      className={`grid ${wordsAt === 'top' ? 'items-start' : 'items-center'} gap-8 pb-2 text-ground-ink lg:grid-cols-[minmax(0,0.85fr)_minmax(0,1.15fr)] lg:gap-12 lg:pl-12`}
    >
      <div className='grid justify-items-start gap-5 lg:gap-6'>
        <LinedKicker line='bg-ground-gold'>{kicker}</LinedKicker>
        <h1
          id={headingId}
          className='text-[3.25rem] font-bold leading-none text-ground-title focus:outline-none sm:whitespace-nowrap sm:text-7xl xl:text-8xl'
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
      </div>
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

// One print: the photo on an off-white card with a deckle edge (styles/prints.css), its shadow on
// the element round it, as a mask clips one. Placed by its class; About lays out its own
export function HeroPrint({ name, picture, photoAspect, className }) {
  return (
    <div className={`deckle-shadow absolute ${className}`} {...{ [`data-${name}-print`]: picture.key }}>
      <div className='deckle-print'>
        <div className={`${PHOTO_ASPECTS[photoAspect] || PHOTO_ASPECTS['3/2']} overflow-hidden bg-atlas-deep`}>
          <picture>
            <source type='image/avif' srcSet={picture.avif} sizes={PRINT_SIZES} />
            <img src={picture.src} srcSet={picture.webp} sizes={PRINT_SIZES} alt='' decoding='async' className='block size-full object-cover' />
          </picture>
        </div>
      </div>
    </div>
  );
}

export default PrintsHero;
