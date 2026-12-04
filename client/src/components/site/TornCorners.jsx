import React from 'react';
// Made by images/src/tools/login-corners.mjs (cut out of the user's own mock-up of the page,
// until they have the pictures they want)
import leftAvif from '@/assets/login/tear-left-425.avif';
import leftWebp from '@/assets/login/tear-left-425.webp';
import rightAvif from '@/assets/login/tear-right-339.avif';
import rightWebp from '@/assets/login/tear-right-339.webp';

const PIECES = [
  // A Lisbon tram, torn from the bottom of the page's left-hand side to its foot
  {
    side: 'left',
    avif: leftAvif,
    webp: leftWebp,
    width: 425,
    height: 544,
    place: 'bottom-0 left-0 w-[clamp(15rem,26.5vw,34rem)]',
  },
  // Mountains over a meadow, torn from the page's top down its right-hand side
  {
    side: 'right',
    avif: rightAvif,
    webp: rightWebp,
    width: 339,
    height: 348,
    place: 'right-0 top-0 w-[clamp(12rem,21.4vw,27rem)]',
  },
];

/**
 * The login page's backdrop (3 Dec 2026, the user's design): two photos torn out with their
 * white paper edge, in the page's bottom-left and top-right corners, under the boarding pass.
 * Decorative; from lg only, as on a narrower screen the card covers them. Lazy, so a phone
 * never fetches them.
 */
export default function TornCorners() {
  return (
    <div aria-hidden='true' data-torn-corners='' className='pointer-events-none absolute inset-0 -z-10 hidden overflow-hidden lg:block'>
      {PIECES.map((piece) => (
        <picture key={piece.side}>
          <source type='image/avif' srcSet={piece.avif} />
          <img
            src={piece.webp}
            alt=''
            width={piece.width}
            height={piece.height}
            loading='lazy'
            decoding='async'
            data-torn-corner={piece.side}
            className={`absolute h-auto drop-shadow-[0_6px_14px_var(--atlas-shadow)] ${piece.place}`}
          />
        </picture>
      ))}
    </div>
  );
}
