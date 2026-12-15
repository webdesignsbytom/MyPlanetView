import React from 'react';
// Icons
import { FaTag } from 'react-icons/fa';
// Utils
import { FOUNDING_NAME, FOUNDING_PROMISE, placesLeftText } from '@/utils/plans/foundingPlaces';

/**
 * The founding members' price above the plans, while places are left (`offer`, GET
 * /billing/founding's). Made to stand out from the page's other notes (16 Dec 2026, the user's
 * wish: "its a bit easy to miss"): the plan cards' two lines (`ticket-edge`'s atlas edge, a line
 * and a fainter one inside it, and their drop shadow; the user: "it looks out of place cos the
 * other container have 2 borders") in full gold, a price tag in a gold well, then three lines,
 * all centred (the user's wishes): its name in the headings' gold, the places left on a line of
 * their own (no colon between them), and the promise. No gold glow round it (the user: "i dont
 * like it glowing").
 */
function PricingFoundingOffer({ offer }) {
  return (
    <div
      className='grid justify-items-center gap-2 rounded-lg border border-atlas-gold bg-linear-to-r from-atlas-raised to-atlas-panel px-5 py-5 text-center shadow-paper outline outline-atlas-gold/70 outline-offset-[-6px] sm:px-8'
      data-founding-offer={offer.left}
    >
      <span aria-hidden='true' className='grid size-10 place-items-center rounded-full bg-atlas-gold text-lg text-atlas-deep' data-founding-icon>
        <FaTag />
      </span>
      <p className='grid justify-items-center gap-0.5 text-sm leading-relaxed text-atlas-cream'>
        <strong className='text-base font-semibold text-atlas-title sm:text-lg'>{FOUNDING_NAME}</strong>{' '}
        <span className='text-base font-semibold' data-founding-places>
          {placesLeftText(offer)}.
        </span>{' '}
        <span>{FOUNDING_PROMISE}</span>
      </p>
    </div>
  );
}

export default PricingFoundingOffer;
