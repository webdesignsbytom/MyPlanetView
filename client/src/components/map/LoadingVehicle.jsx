import React from 'react';

// The windows, hubs and lamps: the page's navy showing through, so each vehicle is a cut-out in the
// loading words' cream (text-atlas-cream, from its parent)
const CUT = 'fill-atlas-night';
// The wheels: the cream, ringed in the navy so they stand apart from the body
function Wheel({ x, y, r }) {
  return (
    <>
      <circle cx={x} cy={y} r={r} className='fill-current stroke-atlas-night' strokeWidth='1' />
      <circle cx={x} cy={y} r={r * 0.35} className={CUT} />
    </>
  );
}

// A jet's side view, facing right (the way it flies)
function Plane({ className }) {
  return (
    <svg viewBox='0 0 64 28' className={className} aria-hidden='true' focusable='false'>
      <g className='fill-current'>
        <path d='M6 12 L3 3 H9 L18 12 Z' />
        <path d='M9 18 L4 23 H9 L16 18 Z' />
        <path d='M6 12 H50 C57 12 62 15 62 17.5 C62 20 57 22 50 22 H12 C9 22 7 20 6 17 Z' />
        <path d='M28 19 L20 27 H26 L40 19 Z' />
      </g>
      <g className={CUT}>
        {[20, 24, 28, 32, 36, 40, 44].map((x) => (
          <circle key={x} cx={x} cy='15.5' r='1.1' />
        ))}
        <path d='M53 14.4 H57.5 C59 14.8 60.2 15.8 60.8 17 H53 Z' />
      </g>
    </svg>
  );
}

// A bullet train, facing right (8 Dec 2026, the user's wishes: modern, not a steam engine; a
// pointed nose, the wheels mostly hidden): a car whose roof slopes in one long curve down to a
// low, pointed nose, and the car behind it; a dark window band, a slanted windscreen, a stripe
// sweeping down to the nose's tip, a low pantograph, and skirts over the wheels (drawn first,
// so the body hides all but their bottoms)
function Train({ className }) {
  return (
    <svg viewBox='0 0 96 30' preserveAspectRatio='xMidYMax meet' className={className} aria-hidden='true' focusable='false'>
      {[8, 13, 33, 38, 52, 57, 80, 85].map((x) => (
        <Wheel key={x} x={x} y={27.6} r={2} />
      ))}
      <g className='fill-current'>
        <path d='M16 12 L19 8.5 H23 V9.3 H19.6 L17.4 12 Z' />
        <path d='M44 12 H7 C4 12 2 13.8 2 16.5 V26.5 C2 27.4 2.6 28 3.5 28 H44 Z' />
        <rect x='43.5' y='14' width='3' height='12' />
        <path d='M46 12 H62 C72 12 80 14.5 87 19.5 C91 22.3 94 24.4 95.5 26 C95.8 26.4 95.5 27 94.6 27.2 L90 28 H46 Z' />
      </g>
      <g className={CUT}>
        <rect x='5' y='15' width='37' height='3.6' rx='1.2' />
        <rect x='48' y='15' width='17' height='3.6' rx='1.2' />
        <path d='M70 14.1 C76.5 14.4 81.5 16.2 85.5 19.1 C83.4 19.4 79 19 75 18.2 C72.6 17.7 70.8 16.2 70 14.1 Z' />
        <rect x='2' y='21.6' width='42' height='1.4' />
        <path d='M46 21.6 H70 C78 21.6 86 22.6 93.4 25 L92.6 25.9 C85.6 23.9 78 23 70 23 H46 Z' />
        <ellipse cx='86' cy='21' rx='1.6' ry='0.65' transform='rotate(28 86 21)' />
      </g>
    </svg>
  );
}

// A coach's side view, facing right
function Bus({ className }) {
  return (
    <svg viewBox='0 0 72 30' preserveAspectRatio='xMidYMax meet' className={className} aria-hidden='true' focusable='false'>
      <path
        className='fill-current'
        d='M2 7 C2 5 3.5 4 5.5 4 H62 C66 4 69 7 70 11 L70.5 21 C70.5 23 69.5 24 67.5 24 H4.5 C3 24 2 23 2 21.5 Z'
      />
      <g className={CUT}>
        {[6, 15, 24, 33, 42, 51].map((x) => (
          <rect key={x} x={x} y='8' width='7' height='7' rx='1' />
        ))}
        <path d='M60 8 H63 C65.5 8 67.2 10 67.8 13 L68 15 H60 Z' />
        <rect x='2' y='18' width='68' height='1.6' />
        <circle cx='68.4' cy='21' r='1.2' />
      </g>
      <Wheel x={15} y={25} r={4.3} />
      <Wheel x={55} y={25} r={4.3} />
    </svg>
  );
}

const VEHICLES = { plane: Plane, train: Train, bus: Bus };

/**
 * One of the loading bar's travellers (LoadingBar; 8 Dec 2026, the user's wish: a plane, then
 * a train, then a bus along the bar): a side view facing right, in the ink of its parent with
 * the navy showing through its windows. Decorative.
 */
function LoadingVehicle({ kind, className = '' }) {
  const Vehicle = VEHICLES[kind];
  return Vehicle ? <Vehicle className={className} /> : null;
}

export default LoadingVehicle;
