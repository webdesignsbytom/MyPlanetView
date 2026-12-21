import React from 'react';
// Components
import Postmark from '@/components/common/Postmark';
// Styles: the deckle-edged prints
import '@/styles/prints.css';

/**
 * The trip page's top's photo (21 Dec 2026, the user's wish: "a image on the right in the hero
 * taken from the trips photo list, a random one each time"): one of the trip's photos
 * (hooks/useTripHeroPhoto.js) on a deckle-edged print, tilted, as the site's heroes have them,
 * under a green "Bon voyage" postmark over its top corner. Named by its caption, else as a photo
 * from the trip. On a phone the print is the column's whole width, so the postmark stays inside
 * its corner there: hanging past it, it made the page 4px wider than the screen.
 */
function TripHeroPrint({ photo, tripTitle }) {
  return (
    <figure className='relative mx-auto w-full max-w-md pt-4 lg:max-w-none' data-trip-hero-photo={photo.id}>
      <div className='deckle-shadow rotate-2'>
        <div className='deckle-print deckle-print-hero'>
          <div className='aspect-[4/3] overflow-hidden bg-atlas-deep'>
            <img
              src={photo.displayUrl || photo.thumbUrl}
              alt={photo.caption || `A photo from ${tripTitle}`}
              decoding='async'
              className='block size-full object-cover'
            />
          </div>
        </div>
      </div>
      <Postmark
        id='trip-hero-postmark'
        top='BON'
        bottom='VOYAGE'
        middle='ship'
        waves
        aria-hidden='true'
        className='postmark-green absolute right-0 top-0 block h-auto w-[38%] -rotate-6 sm:right-[-4%]'
        data-trip-hero-postmark=''
      />
    </figure>
  );
}

export default TripHeroPrint;
