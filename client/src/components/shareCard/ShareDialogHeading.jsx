import React from 'react';

/**
 * The top of a picture's share dialog (19 Dec 2026, the user's design: "do like we do on the
 * country page with the lighter blue"): as a country's ticket heads its card, a lighter strip
 * (`paper-aged`) with the title in bold spaced capitals in the title colour and a line under it on
 * where the picture goes, then the gold rule. Drawn by Modal's `hero`, so the title is the
 * dialog's own (`titleId`) and the close stamp sits in its corner. In the card's own colours, so
 * the lighter navy on the navy and the darker cream on dark mode's cream.
 */
function ShareDialogHeading({ titleId, title, intro = '' }) {
  return (
    <div className='grid' data-share-heading=''>
      <header className='paper-aged grid gap-1 py-4 pr-16 pl-5'>
        <h2
          id={titleId}
          className='text-xl leading-tight font-bold tracking-wider text-balance text-atlas-title uppercase nophone:text-2xl'
        >
          {title}
        </h2>
        {intro ? <p className='text-sm'>{intro}</p> : null}
      </header>
      <span aria-hidden='true' className='atlas-rule mx-5 h-px' data-share-heading-rule='' />
    </div>
  );
}

export default ShareDialogHeading;
