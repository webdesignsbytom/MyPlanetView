import React from 'react';

// A figure space: as wide as a digit, so a number gaining a digit (9 → 10) keeps its columns
const BLANK = '\u2007';

/**
 * A number turning over as a mileage counter does, from `from` to `to` (index.css count-roll):
 * each digit that changes rolls up from its old figure to its new one, a carried 9 too, and the
 * rest stay still. Read out as `to` alone. With reduced motion the new number shows at once.
 */
function RollingCount({ from, to, className = '' }) {
  const width = Math.max(String(from).length, String(to).length);
  const before = String(from).padStart(width, BLANK);
  const after = String(to).padStart(width, BLANK);
  return (
    <span className={`${className} inline-grid grid-flow-col tabular-nums`} data-rolling-count={to}>
      <span className='sr-only'>{to}</span>
      {[...after].map((digit, i) => (
        // The window shows one figure; a changing digit's strip holds its old figure over its new one
        <span key={i} aria-hidden='true' className='h-[1.2em] overflow-hidden leading-[1.2]'>
          {digit === before[i] ? (
            <span className='block'>{digit}</span>
          ) : (
            <span className='grid animate-count-roll' data-rolling-digit=''>
              <span>{before[i]}</span>
              <span>{digit}</span>
            </span>
          )}
        </span>
      ))}
    </span>
  );
}

export default RollingCount;
