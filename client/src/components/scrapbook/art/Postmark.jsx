import React, { useId } from 'react';

// The ring's words: up to this many letters at their size, squeezed to fit after that
const ROOMY = 14;

/**
 * A postmark franked on the page, as on a posted card: a double ring with the place round its
 * top and the day in its middle, and wavy cancellation lines running off it. In the card's ink
 * (`currentColor`). Decorative: the page says where and when in words.
 */
function Postmark({ place, day, className = '' }) {
  const id = useId();
  const name = String(place || '').toUpperCase();
  const [dayMonth, year] = splitDay(day);
  return (
    <svg viewBox='0 0 176 92' aria-hidden='true' focusable='false' className={`block overflow-visible ${className}`} data-postmark=''>
      <defs>
        <path id={`${id}-arc`} d='M16.5 46 A29.5 29.5 0 0 1 75.5 46' />
      </defs>
      <g fill='none' stroke='currentColor' strokeLinecap='round'>
        <circle cx='46' cy='46' r='40' strokeWidth='2.6' />
        <circle cx='46' cy='46' r='25' strokeWidth='1.4' />
        {[22, 36, 50, 64].map((y) => (
          <path key={y} d={`M94 ${y} q9 -7 18 0 t18 0 t18 0 t18 0 t18 0`} strokeWidth='2.2' />
        ))}
      </g>
      <g fill='currentColor' className='scrap-type'>
        <text fontSize='10' letterSpacing='1'>
          <textPath href={`#${id}-arc`} startOffset='50%' textAnchor='middle' {...(name.length > ROOMY ? { textLength: 84, lengthAdjust: 'spacingAndGlyphs' } : {})}>
            {name}
          </textPath>
        </text>
        <text x='46' y='45' fontSize='9.5' textAnchor='middle'>
          {dayMonth}
        </text>
        <text x='46' y='57' fontSize='9.5' textAnchor='middle'>
          {year}
        </text>
      </g>
    </svg>
  );
}

// "12 APR 2019" → ["12 APR", "2019"]
function splitDay(day) {
  const words = String(day || '').split(' ');
  if (words.length < 2) return [day || '', ''];
  return [words.slice(0, -1).join(' '), words[words.length - 1]];
}

export default Postmark;
