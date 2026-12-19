import React from 'react';

// Each step's mark, drawn in gold lines in a 48 × 24 box (a barcode's place before): a ticket's
// price tag saying it's free, four little squares coloured in two by two, a strip of film, and an
// envelope with a wax seal (send it, or keep it sealed)
const MARKS = {
  start: (
    <>
      <rect x='1.5' y='3.5' width='45' height='17' rx='3' strokeDasharray='2.5 2' />
      <text x='24' y='16.2' textAnchor='middle' fontSize='10' fontWeight='700' letterSpacing='1.6' fill='currentColor' stroke='none'>
        FREE
      </text>
    </>
  ),
  colour: (
    <>
      <rect x='2.5' y='7.5' width='8.5' height='8.5' rx='1.5' fill='currentColor' />
      <rect x='14' y='7.5' width='8.5' height='8.5' rx='1.5' fill='currentColor' />
      <rect x='25.5' y='7.5' width='8.5' height='8.5' rx='1.5' />
      <rect x='37' y='7.5' width='8.5' height='8.5' rx='1.5' />
    </>
  ),
  photos: (
    <>
      <rect x='1.5' y='2.5' width='45' height='19' rx='1.5' />
      {[4.5, 11, 17.5, 24, 30.5, 37, 43.5].map((x) => (
        <g key={x} fill='currentColor' stroke='none'>
          <rect x={x - 1.25} y='4.3' width='2.5' height='1.8' rx='0.4' />
          <rect x={x - 1.25} y='17.9' width='2.5' height='1.8' rx='0.4' />
        </g>
      ))}
      <rect x='4' y='8.5' width='11' height='7' rx='0.5' />
      <rect x='18.5' y='8.5' width='11' height='7' rx='0.5' />
      <rect x='33' y='8.5' width='11' height='7' rx='0.5' />
    </>
  ),
  share: (
    <>
      <rect x='8.5' y='3.5' width='31' height='17' rx='1.5' />
      <path d='M 8.5 4 L 24 14 L 39.5 4' />
      <circle cx='24' cy='14' r='3.4' fill='currentColor' />
    </>
  ),
};

/**
 * The mark in the top corner of a "How it works" step ticket on the About page (AboutSteps;
 * 20 Dec 2026, the user's wish: something other than barcodes, different for each): "FREE" on a
 * dashed price tag for starting, squares coloured in for marking countries, a film strip for the
 * photos, a sealed envelope for sharing or keeping it. Decorative, in the ticket's gold.
 */
export default function StepMark({ step, className = '' }) {
  const mark = MARKS[step];
  if (!mark) return null;
  return (
    <svg
      aria-hidden='true'
      focusable='false'
      viewBox='0 0 48 24'
      data-about-step-mark={step}
      className={`text-atlas-gold ${className}`}
      fill='none'
      stroke='currentColor'
      strokeWidth='1.4'
      strokeLinecap='round'
      strokeLinejoin='round'
    >
      {mark}
    </svg>
  );
}
