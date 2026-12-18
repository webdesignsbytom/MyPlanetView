import React from 'react';
// Components
import TicketVisitStamp from './TicketVisitStamp';
// Utils
import { countsAsVisited } from '@/utils/map/visitStatus';
import { formatDay } from '@/utils/functions/dates';

// How the map stands with a place, as a line under its name in the country ticket's header on
// a phone held upright (19 Dec 2026, the user's design: what the stub showed under the poster,
// moved to the top): its round rubber stamp (TicketVisitStamp: the user's wish, "i want my
// rounded visited stamp back", after a pill), then when they first went ("First went 4 Feb
// 2012"), or "Somewhere to go next?" before a visit (no line between them: the user's wish).
// `quiet`: hidden from screen readers, as an editor's "Been there?" and "First went" say the same.
function CountryTicketStatus({ status, firstVisitedOn = null, quiet = false }) {
  const visited = countsAsVisited(status);
  const after = visited ? (firstVisitedOn ? 'first' : null) : 'next';

  return (
    <p
      aria-hidden={quiet ? 'true' : undefined}
      className='grid grid-flow-col items-center justify-start gap-3 text-sm'
      data-ticket-status={status || 'NONE'}
    >
      <TicketVisitStamp status={status} small />
      {after ? (
        <>
          <span className='sr-only'>, </span>
          {after === 'first' ? (
            <span>
              First went <span className='whitespace-nowrap'>{formatDay(firstVisitedOn)}</span>
            </span>
          ) : (
            <span className='italic text-poster-brown'>Somewhere to go next?</span>
          )}
        </>
      ) : null}
    </p>
  );
}

export default CountryTicketStatus;
