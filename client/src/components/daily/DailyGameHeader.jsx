import React from 'react';

/**
 * The daily landmark card's top (19 Dec 2026, the user's drawing, "Winner's ticket"): "Guess the
 * country" and "Today's landmark" side by side, a gold line between them, centred; one over the
 * other on a narrow phone. On the lighter paper with the gold rule under it, as every card's title
 * strip (`PaperCard` `strip`; 21 Dec 2026, the user's wish: headers like this "are supposed to be
 * a lighter blue colour"). "Today's landmark" is the card's heading (`titleId`). No number (19 Dec
 * 2026, the user's wish: "we dont need a number for the landmark game").
 */
function DailyGameHeader({ titleId }) {
  return (
    <header className='grid' data-daily-header='' data-card-strip=''>
      {/* More room above than under, as every card's strip has (PaperCard), so the capitals sit
          in the middle between the card's inner gold line and the rule */}
      <div className='paper-aged grid items-center justify-items-center gap-1 px-6 pb-3 pt-5.5 text-center min-[480px]:grid-cols-[auto_auto_auto] min-[480px]:justify-center min-[480px]:gap-4 sm:px-8'>
        <p className='text-xs uppercase tracking-xl text-atlas-gold sm:text-sm'>Guess the country</p>
        <span aria-hidden='true' className='hidden h-5 w-px bg-atlas-gold min-[480px]:block' />
        <h2 id={titleId} className='text-lg uppercase leading-tight tracking-wide text-atlas-title sm:text-xl'>
          Today’s landmark
        </h2>
      </div>
      <span aria-hidden='true' className='atlas-rule h-px' />
    </header>
  );
}

export default DailyGameHeader;
