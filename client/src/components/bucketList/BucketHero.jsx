import React from 'react';
// Assets
import postmarkPicture from '@/assets/bucketList/travel-postmark-640.png';
// Utils
import { heroPictures } from '@/utils/bucketList/bucketHero';
// Styles
import '@/styles/bucketList.css';

// The words' and lines' colours for each look (the page's `look`)
const HERO_LOOKS = {
  paper: { words: 'text-atlas-deep', title: '', line: 'bg-atlas-gold-muted' },
  navy: { words: 'text-atlas-cream', title: 'text-atlas-title', line: 'bg-atlas-gold' },
};

/**
 * The bucket list page's top (16 Dec 2026, the user's design): "One day, someday" between gold
 * lines, the page's one h1 large, a short gold rule and two lines under it; beside it from `lg`
 * (under it before), two photos on deckle-edged prints, tilted, under an airmail postmark (the
 * photos utils/bucketList/bucketHero.js `HERO_PHOTO_SLUGS`, which need no credit, built into the
 * site with the page). It stands on
 * the page's cream paper (AppPageShell `ground='paper'`), so its words are navy and its lines the
 * darker gold, as in the user's picture. `look` 'navy' (the page's navy copy, 16 Dec 2026, the
 * user's wish: the colours flipped) puts it on the navy leather: cream words, a gold-cream h1,
 * bright gold lines.
 */
function BucketHero({ headingId, look = 'paper' }) {
  const { words, title, line } = HERO_LOOKS[look] || HERO_LOOKS.paper;
  return (
    <header data-bucket-hero='' className={`grid items-center gap-8 pb-2 ${words} lg:grid-cols-[minmax(0,0.85fr)_minmax(0,1.15fr)] lg:gap-12 lg:pl-12`}>
      <div className='grid justify-items-start gap-5 lg:gap-6'>
        <p className='grid grid-cols-[2rem_auto_2rem] items-center gap-3 text-xs uppercase tracking-xl sm:grid-cols-[3.5rem_auto_3.5rem] sm:text-base'>
          <span aria-hidden='true' className={`h-0.5 ${line}`} />
          <span>One day, someday</span>
          <span aria-hidden='true' className={`h-0.5 ${line}`} />
        </p>
        <h1
          id={headingId}
          className={`text-[3.25rem] font-bold leading-none focus:outline-none sm:whitespace-nowrap sm:text-7xl xl:text-8xl ${title}`}
        >
          Bucket list
        </h1>
        <span aria-hidden='true' className={`h-1 w-32 rounded-full ${line}`} />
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
      <HeroPostmark className='right-0 top-[-5%] w-[30%]' />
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

// The user's own "Travel bucket list" postmark (16 Dec 2026: it replaced one drawn in code): its
// ring and plane, and wavy lines running off to its right, in yellow ink on a transparent ground,
// built into the site with the page (assets/bucketList/travel-postmark-640.png: one ink, so a
// 16-colour PNG, 31 KB, is smaller than a WebP or AVIF of it). Nothing behind it: the print
// shows through the ink, as on a real postmark (the user's wish). Decorative.
function HeroPostmark({ className }) {
  return <img src={postmarkPicture} alt='' width={640} height={426} decoding='async' className={`absolute block h-auto ${className}`} data-bucket-postmark='' />;
}

export default BucketHero;
