import React from 'react';

// The windows, hubs and lamps: the sea showing through, so each vehicle is a cut-out in the
// loading words' ink (text-map-sea-ink, from its parent) in every map style
const CUT = 'fill-map-sea';
// The wheels: the ink, ringed in the sea's colour so they stand apart from the body
function Wheel({ x, y, r }) {
  return (
    <>
      <circle cx={x} cy={y} r={r} className='fill-current stroke-map-sea' strokeWidth='1' />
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

// A little steam engine and its carriage, facing right, puffing as it goes (the puffs rise
// above its box, so the picture lets them out)
function Train({ className }) {
  return (
    <svg viewBox='0 0 96 30' preserveAspectRatio='xMidYMax meet' className={`overflow-visible ${className}`} aria-hidden='true' focusable='false'>
      <g className='fill-current'>
        {[0, 0.6].map((behind) => (
          <circle
            key={behind}
            cx='77'
            cy='2'
            r='2.6'
            className='opacity-0 [transform-box:fill-box] origin-center motion-safe:animate-steam-puff'
            style={{ animationDelay: `-${behind}s` }}
          />
        ))}
        <rect x='4' y='6' width='30' height='4' rx='2' />
        <rect x='2' y='9' width='34' height='15' rx='3' />
        <rect x='35' y='19' width='6' height='2' />
        <rect x='38' y='3' width='20' height='3' rx='1.5' />
        <rect x='40' y='5' width='16' height='19' rx='2' />
        <rect x='55' y='11' width='30' height='13' rx='6' />
        <rect x='63' y='8' width='6' height='4' rx='2' />
        <path d='M73 4 H81 L79 11 H75 Z' />
        <path d='M84 18 L93 26 H84 Z' />
        <rect x='40' y='22' width='46' height='3' />
      </g>
      <g className={CUT}>
        {[6, 15, 24].map((x) => (
          <rect key={x} x={x} y='12' width='7' height='6' rx='1' />
        ))}
        <rect x='44' y='8' width='8' height='7' rx='1' />
        <circle cx='86' cy='15' r='1.5' />
      </g>
      {[10, 28, 47, 62, 76].map((x) => (
        <Wheel key={x} x={x} y={26} r={3.8} />
      ))}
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
 * the sea showing through its windows. Decorative.
 */
function LoadingVehicle({ kind, className = '' }) {
  const Vehicle = VEHICLES[kind];
  return Vehicle ? <Vehicle className={className} /> : null;
}

export default LoadingVehicle;
