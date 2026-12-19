import React from 'react';

// The Pricing page's ticket parts (styles/pricing.css .pricing-ticket), shared by the plans'
// boarding passes (PricingPlanCard) and, since 20 Dec 2026 (the user's wish: the page's other
// cards "into our cool style and ticket theme"), "Which plan is right for you?" and what members
// say.

// Small spaced capitals, a ticket's printed labels
export const TICKET_LABEL = 'text-2xs uppercase tracking-xl text-atlas-gold-muted';

// The part after a tear line: the dashed line along its top (`TearLine` punches its ends)
export const AFTER_TEAR = 'relative border-t border-dashed border-atlas-gold-muted';

/**
 * Half-circle punches where a tear line meets the ticket's edge, showing the page's ground with a
 * gold rim, as the boarding pass's (components/auth/BoardingPassStub.jsx); the ticket clips them.
 * Put first in the part after the line (`AFTER_TEAR`).
 */
export function TearLine() {
  return (
    <>
      <span aria-hidden='true' data-ticket-notch='' className='absolute -left-2.5 -top-2.5 z-10 size-5 rounded-full border border-atlas-gold atlas-leather' />
      <span aria-hidden='true' data-ticket-notch='' className='absolute -right-2.5 -top-2.5 z-10 size-5 rounded-full border border-atlas-gold atlas-leather' />
    </>
  );
}

/**
 * A round stamp with the fare class's letter (Y, J, F) large in a double gold ring under "Class",
 * as the contact page's "Air mail"; `small` for a member's quote's stub
 */
export function ClassStamp({ fareClass, small = false }) {
  return (
    <span
      aria-hidden='true'
      data-ticket-stamp={fareClass}
      className={`grid -rotate-12 place-content-center justify-items-center rounded-full border-4 border-double border-atlas-gold font-bold uppercase leading-none text-atlas-gold ${small ? 'size-14' : 'size-16'}`}
    >
      <span className={`${small ? 'text-[0.5rem]' : 'text-[0.55rem]'} tracking-widest`}>Class</span>
      <span className={small ? 'text-xl' : 'text-2xl'}>{fareClass}</span>
    </span>
  );
}

/**
 * A round rubber stamp with an icon (a react-icons component) in a double gold ring, tilted
 * (`tilt`, a rotate class), as the About page's tickets
 */
export function IconStamp({ icon: Icon, tilt = '-rotate-12' }) {
  return (
    <span aria-hidden='true' data-ticket-icon='' className={`grid size-14 place-items-center rounded-full border-4 border-double border-atlas-gold text-2xl text-atlas-gold ${tilt}`}>
      {Icon ? <Icon /> : null}
    </span>
  );
}
