import React from 'react';
// Constants
import { CompanyName } from '@/utils/constants/constants';

/**
 * One inside page of the passport: cream paper (it follows light and dark mode) with a
 * faint printed pattern and the page block's edges round it, the running head along the
 * top, the page's content (scrolling inside the book on wide screens, where the book has a
 * fixed height) and its number at the foot. On wide screens it's an open spread: the fold
 * shades the middle, the running head is split between the two pages and the number sits
 * in the outer corner; the pages' content keeps clear of the fold (two columns, a 4rem gap).
 * `labelledBy` is the id of the page's own h2. `zoom` (under 1) draws the page's content smaller,
 * so a travellers' page fits a phone's screen (PassportBook, phoneBookFit); its running head and
 * number keep their size. `measureZoom` (under 1, the book's hidden copies only) lays the content
 * out as that zoom would, as wide as it would have room for, at full size, to be measured. On a
 * phone the head, content and number have a little less room above and below them than on a
 * wide screen (19 Dec 2026, the same wish).
 */
function PassportLeaf({ pageNumber, labelledBy, zoom = 1, measureZoom = 1, children }) {
  const smaller = zoom < 1;
  const contentStyle = smaller ? { zoom } : measureZoom < 1 ? { width: `calc(100% / ${measureZoom})` } : undefined;
  return (
    <section
      aria-labelledby={labelledBy}
      className='passport-pages relative grid h-full min-h-0 grid-rows-[auto_minmax(0,1fr)_auto] bg-paper-cream bg-[repeating-radial-gradient(circle_at_50%_45%,transparent_0_14px,color-mix(in_oklab,var(--colour9)_7%,transparent)_14px_15px)] text-colour4 md:bg-[length:50%_100%]'
    >
      <p
        aria-hidden='true'
        className='grid border-b border-dashed border-colour9/50 px-5 py-1.5 text-center font-travel text-xs uppercase tracking-2xl text-colour9 md:grid-cols-2 md:py-2'
      >
        <span>
          {CompanyName}
          <span className='md:hidden'> · Passport</span>
        </span>
        <span className='hidden md:block'>Passport</span>
      </p>
      {/* A scrollbar's room kept on both sides, so the two pages stay either side of the fold. On a
          touch screen, a phone or a tablet, no scrollbar at all: the page still scrolls by finger
          (20 Dec 2026, the user's wish: "The passport on phones and tablets should have the
          scrollbar hidden"; the site's 8px one was drawn down the page's right edge) */}
      <div
        data-leaf-scroll=''
        className='grid min-h-0 grid-cols-[minmax(0,1fr)] content-start overflow-y-auto px-5 py-3 sm:px-8 md:py-5 md:[scrollbar-gutter:stable_both-edges] pointer-coarse:[scrollbar-width:none] pointer-coarse:[&::-webkit-scrollbar]:hidden'
      >
        {/* The part drawn smaller (and measured by the book) */}
        <div className='grid content-start' data-leaf-content='' data-page-zoom={smaller ? zoom : undefined} style={contentStyle}>
          {children}
        </div>
      </div>
      <p className='px-5 py-1 text-center font-travel text-sm text-colour9 md:px-8 md:py-2 md:text-right'>
        <span className='sr-only'>Page </span>
        {pageNumber}
      </p>
      <span aria-hidden='true' className='passport-fold pointer-events-none absolute inset-y-0 left-1/2 hidden w-12 -translate-x-1/2 md:block' />
    </section>
  );
}

export default PassportLeaf;
