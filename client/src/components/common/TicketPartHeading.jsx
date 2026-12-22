import React from 'react';

/**
 * The head of a half of the trip's people ticket (TripHeader's `data-trip-people`; 20 Dec 2026, the
 * user's wish: "merge these two and style them better"): its icon on a tilted gold rubber stamp,
 * its name in gold spaced capitals beside it, as About's groups head their tickets. `as` the
 * element: an h2 where the half is a region named by it, a `p` hidden from screen readers where
 * something else names it (who went: the chips' own legend). A comparison's ticket of its link and
 * your map heads its halves with it too (components/vs/VsDetail.jsx; 21 Dec 2026).
 */
function TicketPartHeading({ as = 'p', id, icon, children, ...rest }) {
  const Tag = as;
  return (
    <Tag
      id={id}
      className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3 text-xs font-bold uppercase tracking-xl text-atlas-gold'
      data-ticket-part-heading=''
      {...rest}
    >
      <span aria-hidden='true' className='grid size-11 -rotate-12 place-items-center rounded-full border-4 border-double border-atlas-gold text-base'>
        {icon}
      </span>
      <span>{children}</span>
    </Tag>
  );
}

export default TicketPartHeading;
