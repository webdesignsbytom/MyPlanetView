import React from 'react';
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
 * The gifts banner's stamp: the site's name round the top, "A year of travel" round the foot, a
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
