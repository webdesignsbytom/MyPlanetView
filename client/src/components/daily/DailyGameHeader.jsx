import React from 'react';

/**
 * The daily landmark card's top (19 Dec 2026, the user's drawing, "Winner's ticket"): "Guess the
 * country" and "Today's landmark" side by side, a gold line between them, centred over a gold
 * rule; one over the other on a narrow phone. "Today's landmark" is the card's heading
 * (`titleId`). No number (the same day, the user's wish: "we dont need a number for the
 * landmark game").
 */
function DailyGameHeader({ titleId }) {
  return (
    <header className='grid justify-items-center gap-3 px-6 pt-5 sm:px-8' data-daily-header=''>
      <div className='grid items-center justify-items-center gap-1 text-center min-[480px]:grid-cols-[auto_auto_auto] min-[480px]:gap-4'>
        <p className='text-xs uppercase tracking-xl text-atlas-gold sm:text-sm'>Guess the country</p>
        <span aria-hidden='true' className='hidden h-5 w-px bg-atlas-gold min-[480px]:block' />
        <h2 id={titleId} className='text-lg uppercase leading-tight tracking-wide text-atlas-title sm:text-xl'>
          Today’s landmark
        </h2>
      </div>
      <span aria-hidden='true' className='atlas-rule h-px w-4/5' />
    </header>
  );
}

export default DailyGameHeader;
