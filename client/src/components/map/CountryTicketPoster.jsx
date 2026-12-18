import React, { useState } from 'react';
// Components
import PosterImage from './PosterImage';
import PosterPlaceholder from './PosterPlaceholder';
import PosterViewer from './PosterViewer';
// Data
import { postersFor } from '@/utils/map/posterData';

// A country ticket's travel poster: a press shows it full screen (PosterViewer; 17 Nov 2026,
// the user's wish), and a place without one has the placeholder card. In the stub on the
// ticket's left (CountryTicketStub), or `small` in the header beside the name on a phone held
// upright (CountryTicket's `poster`; 19 Dec 2026, the user's design), where the placeholder is
// a small card of its own, the name being beside it.
function CountryTicketPoster({ code, countryName, small = false }) {
  const [poster] = postersFor(code);
  const [viewing, setViewing] = useState(false);

  return (
    <>
      {poster ? (
        <button
          type='button'
          onClick={() => setViewing(true)}
          aria-label={`Show the travel poster for ${countryName} full screen`}
          className='grid cursor-zoom-in transition hover:brightness-105'
          data-ticket-poster=''
        >
          <PosterImage
            poster={poster}
            alt=''
            // No cream border: the posters have their own printed one (17 Nov 2026)
            className='overflow-hidden shadow-paper'
          />
        </button>
      ) : (
        <PosterPlaceholder countryName={countryName} compact={!small} small={small} />
      )}
      {viewing && poster ? <PosterViewer poster={poster} countryName={countryName} onClose={() => setViewing(false)} /> : null}
    </>
  );
}

export default CountryTicketPoster;
