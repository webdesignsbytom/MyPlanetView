import React from 'react';
// Icons
import { FaPlane } from 'react-icons/fa';
// Utils
import { heroPictures } from '@/utils/bucketList/bucketHero';
// Styles
import '@/styles/bucketList.css';

/**
 * The bucket list page's top (16 Dec 2026, the user's design): "One day, someday" between gold
 * lines, the page's one h1 large, a short gold rule and two lines under it; beside it from `lg`
 * (under it before), two photos on deckle-edged prints, tilted, under an airmail postmark (the
 * photos utils/bucketList/bucketHero.js `HERO_PHOTO_SLUGS`, which need no credit, built into the
 * site with the page). It stands on
 * the page's cream paper (AppPageShell `ground='paper'`), so its words are navy and its lines the
 * darker gold, as in the user's picture.
 */
function BucketHero({ headingId }) {
  return (
    <header data-bucket-hero='' className='grid items-center gap-8 pb-2 text-atlas-deep lg:grid-cols-[minmax(0,0.85fr)_minmax(0,1.15fr)] lg:gap-12 lg:pl-12'>
      <div className='grid justify-items-start gap-5 lg:gap-6'>
        <p className='grid grid-cols-[2rem_auto_2rem] items-center gap-3 text-xs uppercase tracking-xl sm:grid-cols-[3.5rem_auto_3.5rem] sm:text-base'>
          <span aria-hidden='true' className='h-0.5 bg-atlas-gold-muted' />
          <span>One day, someday</span>
          <span aria-hidden='true' className='h-0.5 bg-atlas-gold-muted' />
        </p>
        <h1
          id={headingId}
          className='text-[3.25rem] font-bold leading-none focus:outline-none sm:whitespace-nowrap sm:text-7xl xl:text-8xl'
        >
          Bucket list
        </h1>
        <span aria-hidden='true' className='h-1 w-32 rounded-full bg-atlas-gold-muted' />
        <p className='text-xl leading-snug sm:text-2xl xl:text-[1.75rem]'>
          <span className='block'>Life is full of extraordinary experiences.</span>{' '}
          <span className='block'>Make a list of the ones you want to make your own.</span>
        </p>
      </div>
      <HeroPrints />
    </header>
  );
}

// The two prints and the postmark, laid out as the design's (the front print the bigger, on the
// right; the postmark over its top corner, its lines running off the right)
function HeroPrints() {
  const [front, back] = heroPictures();
  return (
    <div aria-hidden='true' className='relative aspect-[2/1] w-full max-w-xl justify-self-center lg:max-w-none' data-bucket-prints=''>
      <HeroPrint picture={back} className='left-0 top-0 w-[50%] -rotate-6' />
      <HeroPrint picture={front} className='right-[4%] top-[9%] w-[60%] rotate-3' />
      <HeroPostmark className='right-0 top-[-4%] w-[31%]' />
    </div>
  );
}

// How wide a print is drawn: at most about 560px beside the words from lg, else up to 60% of
// the screen
const PRINT_SIZES = '(min-width: 1024px) 560px, 60vw';

// One print: the photo on cream with a deckle edge (styles/bucketList.css), its shadow on the
// element round it, as a mask clips one
function HeroPrint({ picture, className }) {
  return (
    <div className={`deckle-shadow absolute ${className}`} data-bucket-print={picture.key}>
      <div className='deckle-print'>
        <div className='aspect-[3/2] overflow-hidden bg-atlas-deep'>
          <picture>
            <source type='image/avif' srcSet={picture.avif} sizes={PRINT_SIZES} />
            <img src={picture.src} srcSet={picture.webp} sizes={PRINT_SIZES} alt='' decoding='async' className='block size-full object-cover' />
          </picture>
        </div>
      </div>
    </div>
  );
}

// The postmark's ring of stars: a five-pointed star's ten corners round (cx, cy)
const STAR_COUNT = 16;
const STAR_RING = 40.5;
function starPoints(cx, cy, outer) {
  const inner = outer * 0.45;
  return Array.from({ length: 10 }, (_, i) => {
    const r = i % 2 ? inner : outer;
    const angle = (Math.PI / 5) * i - Math.PI / 2;
    return `${(cx + r * Math.cos(angle)).toFixed(2)},${(cy + r * Math.sin(angle)).toFixed(2)}`;
  }).join(' ');
}
const STARS = Array.from({ length: STAR_COUNT }, (_, i) => {
  const angle = ((Math.PI * 2) / STAR_COUNT) * i;
  return starPoints(55 + STAR_RING * Math.cos(angle), 55 + STAR_RING * Math.sin(angle), 2.6);
});

// An airmail postmark: a double ring with a ring of stars and a plane in its middle, and wavy
// cancellation lines running off to its right, in the darker gold on the cream paper (filled with
// the paper, so the print under it doesn't show through). Decorative.
function HeroPostmark({ className }) {
  return (
    <div className={`absolute ${className}`} data-bucket-postmark=''>
      <svg viewBox='0 0 180 110' className='block w-full overflow-visible text-atlas-gold-muted'>
        <g fill='none' stroke='currentColor' strokeLinecap='round'>
          {[30, 44, 58, 72].map((y) => (
            <path key={y} d={`M104 ${y} q6 -5 12 0 t12 0 t12 0 t12 0 t12 0 t12 0`} strokeWidth='1.8' />
          ))}
        </g>
        <circle cx='55' cy='55' r='50' strokeWidth='3' stroke='currentColor' className='fill-atlas-paper' />
        <circle cx='55' cy='55' r='45.5' strokeWidth='1' stroke='currentColor' fill='none' />
        <circle cx='55' cy='55' r='35' strokeWidth='1.5' stroke='currentColor' fill='none' />
        <g fill='currentColor'>
          {STARS.map((points) => (
            <polygon key={points} points={points} />
          ))}
        </g>
      </svg>
      <FaPlane className='absolute left-[30.5%] top-1/2 h-auto w-[19%] -translate-x-1/2 -translate-y-1/2 -rotate-[35deg] text-atlas-gold-muted' />
    </div>
  );
}

export default BucketHero;
