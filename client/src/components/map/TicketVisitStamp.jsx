import React from 'react';
// Utils
import { VISIT_STATUS_LABELS, countsAsVisited } from '@/utils/map/visitStatus';

// The country ticket's round rubber stamp: how the map stands with a place ("Visited", "Lived
// there", "Want to go", "Not been yet") in a tilted double ring, red (the atlas look's gold) once
// visited or lived in, brown otherwise. In the stub under the poster (CountryTicketStub), and
// `small` in the header's status line on a phone held upright (CountryTicketStatus; 19 Dec 2026,
// the user's wish: "i want my rounded visited stamp back"). Its words are left to whoever uses it
// to hide from screen readers.
function TicketVisitStamp({ status, small = false, ...rest }) {
  const visited = countsAsVisited(status);
  // The small one no taller than leaves the header as tall as the poster beside it (19 Dec 2026,
  // the user's wish: "a little smaller so the container doesnt stretch so much"), its words in a
  // box narrow enough to keep them off the ring ("NOT / BEEN / YET")
  const size = small ? 'h-[3.25rem] w-[3.25rem] border-[3px] p-1 text-[0.5625rem]' : 'h-20 w-20 border-4 p-1 text-xs';

  return (
    <span
      className={`grid ${size} -rotate-12 place-content-center rounded-full border-double text-center font-travel uppercase leading-tight ${
        visited ? 'border-poster-red text-poster-red' : 'border-poster-brown text-poster-brown'
      }`}
      data-ticket-stamp={status || 'NONE'}
      {...rest}
    >
      {status ? VISIT_STATUS_LABELS[status] : 'Not been yet'}
    </span>
  );
}

export default TicketVisitStamp;
