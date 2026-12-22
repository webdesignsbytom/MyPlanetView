import React from 'react';
// Data: the site's own icons, not react-icons, as the home page (eager) shows it too
import { TAG_ICON } from '@/utils/data/svgIcons';
// Utils
import { FOUNDING_NAME, FOUNDING_PROMISE, placesLeftText } from '@/utils/plans/foundingPlaces';
// Components
import SvgIcon from '@/components/common/SvgIcon';
// Styles: its ticket (.pricing-ticket), so it looks the same wherever it's shown
import '@/styles/pricing.css';

/**
 * The founding members' price above the plans, while places are left (`offer`, GET
 * /billing/founding's). Made to stand out from the page's other notes (16 Dec 2026, the user's
 * wish: "its a bit easy to miss"): the plans' tickets' two lines (`pricing-ticket` in
 * styles/pricing.css since 19 Dec 2026: the edge and a dashed line inside it, and their drop
 * shadow; the user: "it looks out of place cos the other container have 2 borders"), a price tag
 * in a gold well, then three lines,
 * all centred (the user's wishes): its name in the headings' gold, the places left on a line of
 * their own (no colon between them), and the promise. No gold glow round it (the user: "i dont
 * like it glowing").
 * The home page shows it over its plans too (components/home/HomePlans.jsx; 21 Dec 2026, the
 * user's wish), so it imports nothing heavy.
 */
function PricingFoundingOffer({ offer }) {
  return (
    <div
      className='pricing-ticket relative grid justify-items-center gap-2 rounded-2xl px-5 py-5 text-center sm:px-8'
      data-founding-offer={offer.left}
    >
      <span aria-hidden='true' className='grid size-10 place-items-center rounded-full bg-atlas-gold text-lg text-atlas-deep' data-founding-icon>
        <SvgIcon icon={TAG_ICON} />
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
