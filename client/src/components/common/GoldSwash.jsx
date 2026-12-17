import React from 'react';

/**
 * A gold flourish under a heading, thick in the middle and fine at its ends (17 Dec 2026, About's
 * design), in the text's colour. Decorative; size it with its class. Every page's title has it in
 * place of a straight rule (17 Dec 2026, the user's wish: "use that on the other pages from now on").
 */
function GoldSwash({ className = '' }) {
  return (
    <svg viewBox='0 0 200 16' aria-hidden='true' focusable='false' className={className} data-gold-swash=''>
      <path d='M 2 11 C 50 2 120 1 198 7 C 120 5 52 7 2 11 Z' fill='currentColor' />
    </svg>
  );
}

export default GoldSwash;
