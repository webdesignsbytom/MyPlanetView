import React from 'react';
// Components
import ShareMapPicture from './ShareMapPicture';

/**
 * The top of the share dialog (17 Dec 2026, the user's design): a card with a gold edge, the
 * picture of what's shared on the left (`picture`: `{ codes, pins }`, the places in gold and the
 * map's pins; ShareMapPicture), a gold rule, then its name and `children` (who can open it) on the
 * right. Stacked on a phone, the picture over the name; with no picture, the name alone.
 */
// `placeholder`: the picture's room alone (ShareLoading's unseen layout)
function SharePreview({ name, picture = null, placeholder = false, children }) {
  return (
    <div
      data-share-preview=''
      className={`grid overflow-hidden rounded-xl border border-atlas-gold-muted bg-atlas-deep/60 ${
        picture ? 'sm:grid-cols-[minmax(0,1.55fr)_1px_minmax(0,1fr)] sm:items-center' : ''
      }`}
    >
      {picture ? (
        <>
          <div className='grid p-3'>
            {placeholder ? <div className='aspect-[50/21]' /> : <ShareMapPicture codes={picture.codes} pins={picture.pins} />}
          </div>
          <span aria-hidden='true' className='hidden h-3/4 w-px bg-atlas-gold-muted/70 sm:block' />
        </>
      ) : null}
      <div className={`grid content-center gap-3 px-4 pb-4 sm:py-4 sm:pl-5 ${picture ? 'pt-1' : 'pt-4'}`}>
        <p className='break-words text-xl leading-tight text-atlas-cream sm:text-3xl' data-share-name=''>
          {name}
        </p>
        {children}
      </div>
    </div>
  );
}

export default SharePreview;
