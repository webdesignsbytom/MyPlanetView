import React, { useId } from 'react';

/**
 * The ring binder down a page's left: three holes punched through the card, each with a
 * metal ring through it, curving out past the page's edge. Decorative.
 */
function BinderRings() {
  const id = useId();
  return (
    <span className='scrap-rings' aria-hidden='true'>
      {[0, 1, 2].map((i) => (
        <svg key={i} viewBox='0 0 64 40' className='scrap-ring' focusable='false'>
          <defs>
            <linearGradient id={`${id}-metal-${i}`} x1='0' y1='0' x2='0' y2='1'>
              <stop offset='0' className='scrap-ring-light' />
              <stop offset='0.45' className='scrap-ring-mid' />
              <stop offset='1' className='scrap-ring-dark' />
            </linearGradient>
          </defs>
          <circle cx='44' cy='22' r='7.5' className='scrap-ring-washer' />
          <circle cx='44' cy='22' r='5' className='scrap-ring-hole' />
          <path d='M44 23 C42 6 14 2 2 12' fill='none' strokeWidth='6' strokeLinecap='round' className='scrap-ring-shadow' />
          <path d='M44 21 C42 4 14 0 2 10' fill='none' stroke={`url(#${id}-metal-${i})`} strokeWidth='5' strokeLinecap='round' />
        </svg>
      ))}
    </span>
  );
}

export default BinderRings;
