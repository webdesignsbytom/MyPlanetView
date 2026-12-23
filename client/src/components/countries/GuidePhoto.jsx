import React from 'react';
// Styles: the deckle-edged prints
import '@/styles/prints.css';
import NewTabHint from '@/components/common/NewTabHint';

const CREDIT_LINK = 'underline underline-offset-2 hover:opacity-80';

/**
 * A photo's credit, as its licence asks: "Photo: <author>, <licence>", the author linked to the
 * photo's Commons page and the licence to its text. `photo` comes from
 * utils/countries/guidePhotos.js.
 */
export function GuidePhotoCredit({ photo }) {
  return (
    <span className='opacity-80'>
      Photo:{' '}
      <a href={photo.source} target='_blank' rel='noopener noreferrer' className={CREDIT_LINK}>
        {photo.author}
        <NewTabHint />
      </a>
      {photo.licence ? ', ' : null}
      {photo.licence && photo.licenceUrl ? (
        <a href={photo.licenceUrl} target='_blank' rel='noopener noreferrer license' className={CREDIT_LINK}>
          {photo.licence}
          <NewTabHint />
        </a>
      ) : (
        photo.licence
      )}
    </span>
  );
}

/**
 * A photo on a country guide, cropped to the frame's shape (`frameClass`: an aspect-* class),
 * with the credit its licence asks for under it (GuidePhotoCredit). As a print in a white frame
 * (like the map's landmark cards), or with `look` 'deckle' (19 Dec 2026, the guides' new look,
 * the user's wish: the bucket list's) on an off-white card with a deckle edge, as the heroes'
 * prints. `alt` is '' where the photo only illustrates a name given beside it; `caption` names
 * what it shows, above the credit.
 */
function GuidePhoto({ photo, alt = '', caption = null, frameClass = 'aspect-[4/3]', tilt = '', eager = false, look = 'frame' }) {
  const picture = (
    <picture className='block h-full w-full'>
      <source type='image/avif' srcSet={photo.avif} />
      <img
        src={photo.webp}
        alt={alt}
        width={photo.width}
        height={photo.height}
        loading={eager ? 'eager' : 'lazy'}
        decoding='async'
        referrerPolicy='no-referrer'
        className='block h-full w-full object-cover'
      />
    </picture>
  );
  return (
    <figure className='grid content-start gap-1.5'>
      {look === 'deckle' ? (
        <div className={`deckle-shadow ${tilt}`} data-guide-print=''>
          <div className='deckle-print'>
            <div className={`overflow-hidden bg-atlas-deep ${frameClass}`}>{picture}</div>
          </div>
        </div>
      ) : (
        <div className={`overflow-hidden border-4 border-photo-white bg-photo-white shadow-paper ${frameClass} ${tilt}`} data-guide-photo-frame=''>
          {picture}
        </div>
      )}
      <figcaption className={`grid gap-0.5 text-xs leading-snug [overflow-wrap:anywhere] ${look === 'deckle' ? 'pt-1' : ''}`}>
        {caption ? <span className='text-sm font-medium'>{caption}</span> : null}
        <GuidePhotoCredit photo={photo} />
      </figcaption>
    </figure>
  );
}

export default GuidePhoto;
