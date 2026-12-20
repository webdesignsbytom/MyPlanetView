import React, { useId } from 'react';
// Constants
import { CompanyName } from '@/utils/constants/constants';
// Components
import RoundStamp from '@/components/common/RoundStamp';

// How a banner's stamp is drawn in its own part of the card (Vs mode's, components/challenges/
// VsModeCard.jsx): whole, never running off the card (19 Dec 2026, the user's wish: "these stamps
// need to be inside the container")
export const BANNER_STAMP_SIZE = 'pointer-events-none w-full max-w-40 sm:max-w-52';

/**
 * The extra maps banner's round gold stamp (19 Dec 2026, the user's wish: the Pricing page in a
 * travel ticket style, as Vs mode's card): the site's name round the top, "More than one" round
 * the foot, a folded map over the band, "Extra maps" knocked out of it. Decoration.
 */
export function ExtraMapsStamp({ className = '' }) {
  return (
    <RoundStamp
      top={CompanyName.toUpperCase()}
      foot='MORE THAN ONE'
      band='EXTRA MAPS'
      ink='text-atlas-gold'
      tilt={-9}
      className={className}
      data-pricing-stamp='extra-maps'
      emblem={
        <g fill='none' stroke='currentColor' strokeWidth='3' strokeLinejoin='round'>
          {/* A map folded in three, a pin in its middle panel */}
          <path d='M92 58L109 52L126 58L144 52V92L126 98L109 92L92 98Z' />
          <path d='M109 52V92M126 58V98' />
          <circle cx='117.5' cy='72' r='4' fill='currentColor' stroke='none' />
        </g>
      }
    />
  );
}

/**
 * A class's "Ad free" stamp, for the line about ads under the plans (PricingAdFree; 20 Dec 2026,
 * the user's wish: "a stamp for each class"): the class round the top (`top`), what it means round
 * the foot (`foot`), an eye struck through over the band, "Ad free" knocked out of it. `planId` its
 * mark (`data-pricing-ads-stamp`), `tilt` its angle. Decoration.
 */
export function AdFreeStamp({ planId, top, foot, tilt = -8, className = '' }) {
  const id = useId().replace(/[^a-zA-Z0-9_-]/g, '');
  return (
    <RoundStamp
      top={top}
      foot={foot}
      band='AD FREE'
      ink='text-atlas-gold'
      tilt={tilt}
      className={className}
      data-pricing-ads-stamp={planId}
      emblem={
        <>
          {/* The slash cut out of the eye, so the stroke across it reads as one line */}
          <defs>
            <mask id={`${id}-slash`}>
              <rect width='240' height='240' fill='white' />
              <path d='M96 99L144 57' stroke='black' strokeWidth='11' strokeLinecap='round' />
            </mask>
          </defs>
          <g fill='none' stroke='currentColor' strokeWidth='3.2' mask={`url(#${id}-slash)`}>
            <path d='M90 78C99 66 109 60 120 60C131 60 141 66 150 78C141 90 131 96 120 96C109 96 99 90 90 78Z' strokeLinejoin='round' />
            <circle cx='120' cy='78' r='9' />
            <circle cx='120' cy='78' r='3.5' fill='currentColor' stroke='none' />
          </g>
          <path d='M96 99L144 57' fill='none' stroke='currentColor' strokeWidth='4' strokeLinecap='round' />
        </>
      }
    />
  );
}

/**
 * The gifts banner's stamp:the site's name round the top, "A year of travel" round the foot, a
 * present with its bow over the band, "Gift" knocked out of it. Decoration.
 */
export function GiftStamp({ className = '' }) {
  return (
    <RoundStamp
      top={CompanyName.toUpperCase()}
      foot='A YEAR OF TRAVEL'
      band='GIFT'
      ink='text-atlas-gold'
      tilt={8}
      className={className}
      data-pricing-stamp='gift'
      emblem={
        <g fill='none' stroke='currentColor' strokeWidth='3' strokeLinejoin='round'>
          {/* The box, its lid, the ribbon down the middle and a bow on top */}
          <rect x='98' y='71' width='44' height='27' />
          <rect x='94' y='62' width='52' height='9' />
          <path d='M120 62V98' />
          <path d='M120 62C112 50 100 51 105 59C108 63 114 62 120 62C126 62 132 63 135 59C140 51 128 50 120 62Z' />
        </g>
      }
    />
  );
}
