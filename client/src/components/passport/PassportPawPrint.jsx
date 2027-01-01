import React from 'react';

/**
 * A pet's mark where people sign on a passport page (1 Jan 2027, the user's pick: "a paw
 * print", drawn by the site so nobody has to draw one): four toes over the main pad, in the
 * signature's ink (PassportSignature), tilted a little as a real print lands. Decoration: the
 * page's "Paw print" label says what it is.
 */
function PassportPawPrint({ className = 'h-12' }) {
  return (
    <svg viewBox='0 0 100 100' aria-hidden='true' focusable='false' className={`w-auto text-colour4 ${className}`} data-paw-print=''>
      <g fill='currentColor' transform='rotate(-12 50 50)'>
        {/* The toes, the middle two a little higher */}
        <ellipse cx='22' cy='44' rx='9' ry='12' transform='rotate(-20 22 44)' />
        <ellipse cx='39' cy='25' rx='9.5' ry='13' transform='rotate(-6 39 25)' />
        <ellipse cx='61' cy='25' rx='9.5' ry='13' transform='rotate(6 61 25)' />
        <ellipse cx='78' cy='44' rx='9' ry='12' transform='rotate(20 78 44)' />
        {/* The main pad */}
        <path d='M50 47c-11 0-27 17-27 29 0 9 7 13 15 13 5 0 8-3 12-3s7 3 12 3c8 0 15-4 15-13 0-12-16-29-27-29z' />
      </g>
    </svg>
  );
}

export default PassportPawPrint;
