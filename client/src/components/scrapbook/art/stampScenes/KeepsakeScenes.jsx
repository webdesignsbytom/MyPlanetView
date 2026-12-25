import React from 'react';
import { Sky } from './ScenePieces';
import { facetStar } from './sceneShapes';

// Postage stamp scenes of classic things (art/StampScene.jsx; 25 Dec 2026, the user: "do all of
// them"): a post box with letters, an envelope with a wax seal, a quill and an inkpot, a
// telescope and a sextant on a chart, a ship in a bottle.

// The bricks of the wall behind the post box: rows 3 high, every other row half a brick over
const BRICKS = Array.from({ length: 17 }, (_, row) => {
  const y = row * 3;
  const joints = Array.from({ length: 8 }, (_, i) => i * 7 + (row % 2 ? 3.5 : 0))
    .map((x) => `M${x} ${y} V${y + 3}`)
    .join(' ');
  return `M0 ${y} H52 ${joints}`;
}).join(' ');

export function LetterBox({ id }) {
  return (
    <>
      <Sky id={id} top='2' bottom='3' />
      <path className='s-line-0' strokeWidth='0.25' strokeOpacity='0.35' d={BRICKS} />
      <rect y='50' width='52' height='10' className='s-1' />
      <path className='s-line-0' strokeWidth='0.3' strokeOpacity='0.5' d='M0 50 H52 M10 50 L6 60 M30 50 L30 60 M46 50 L50 60' />
      <path className='s-0' d='M17 50 V22 Q17 14.4 26 14.4 Q35 14.4 35 22 V50 Z' />
      <path className='s-1' d='M16 21.6 H36 V24 H16 Z' />
      <path className='s-gold' d='M24.6 14.6 Q26 11.6 27.4 14.6 Z' />
      <path className='s-gold' d='M19 27 H33 V30.4 H19 Z' />
      <rect x='20.4' y='28' width='11.2' height='1.4' className='s-0' />
      <rect x='21.6' y='33' width='8.8' height='5.4' className='s-hi' />
      <path className='s-line-0' strokeWidth='0.3' d='M23 34.6 H29 M23 36 H29 M24.4 37.2 H27.6' />
      <rect x='15.6' y='47.6' width='20.8' height='2.4' className='s-0' />
      <path className='s-line-gold' strokeWidth='0.4' d='M17 44.6 H35' />
      <g transform='rotate(-14 26 22)'>
        <rect x='21.4' y='18.6' width='9' height='6' className='s-hi' />
        <path className='s-line-0' strokeWidth='0.35' d='M21.4 18.6 L25.9 22 L30.4 18.6' />
      </g>
      <g transform='rotate(8 42 46)'>
        <rect x='37.6' y='43' width='8.4' height='5.4' className='s-hi' />
        <path className='s-line-0' strokeWidth='0.35' d='M37.6 43 L41.8 46 L46 43' />
        <rect x='43.4' y='43.8' width='1.8' height='2' className='s-gold' />
      </g>
    </>
  );
}

const SEAL_STAR = facetStar(26, 32.4, 5, 3.2, 1.3);

export function Sealed({ id }) {
  return (
    <>
      <Sky id={id} top='2' bottom='4' />
      <rect x='10' y='19' width='32' height='24' className='s-hi' />
      <path className='s-5' d='M10 43 L26 31 L42 43 Z' />
      <path className='s-4' fillOpacity='0.5' d='M10 19 L22 31 L10 43 Z M42 19 L30 31 L42 43 Z' />
      <path className='s-5' d='M10 19 L26 33 L42 19 Z' />
      <path className='s-line-0' strokeWidth='0.4' strokeOpacity='0.6' d='M10 19 L26 33 L42 19 M10 43 L22.6 33.4 M42 43 L29.4 33.4' />
      <path className='s-1' d='M23.6 36.4 L21.4 43.4 L23.6 42 L24.8 44 L25.8 37 Z M28.4 36.4 L30.6 43.4 L28.4 42 L27.2 44 L26.2 37 Z' />
      <path className='s-1' d='M26 26.4 Q28 26 29.2 27.6 Q31.6 28.4 31.4 30.8 Q32.6 33 31 35 Q30.4 37.6 27.8 37.6 Q26 39 24.2 37.6 Q21.4 37.6 21 35 Q19.4 33 20.6 30.8 Q20.4 28.4 22.8 27.6 Q24 26 26 26.4 Z' />
      <circle cx='26' cy='32.4' r='4' className='s-0' />
      {SEAL_STAR.map((facet) => (
        <g key={facet.light}>
          <path className='s-gold' d={facet.light} />
          <path className='s-gold-dark' d={facet.dark} />
        </g>
      ))}
    </>
  );
}

export function Quill({ id }) {
  return (
    <>
      <Sky id={id} top='2' bottom='3' />
      <g transform='rotate(-8 22 32)'>
        <rect x='8' y='13' width='26' height='35' className='s-hi' />
        <path className='s-5' fillOpacity='0.6' d='M30 48 L34 44 V48 Z' />
        <path
          className='s-line-0'
          strokeWidth='0.35'
          strokeOpacity='0.45'
          d='M11 18 H31 M11 21 H29 M11 24 H31 M11 27 H26 M11 30 H31 M11 33 H30 M11 36 H24 M11 39 H31 M11 42 H22'
        />
        <path className='s-line-0' strokeWidth='0.4' strokeOpacity='0.6' d='M22 45 q2 -2.4 3 0 t3 0 q1.4 -1 3 -0.4' />
      </g>
      <circle cx='18' cy='44' r='0.9' className='s-0' />
      <path className='s-0' d='M34 53 V46 Q34 44.4 36 44 H42 Q44 44.4 44 46 V53 Z' />
      <path className='s-1' d='M37 44 V42 H41 V44 Z' />
      <rect x='35.6' y='48' width='6.8' height='2.4' className='s-gold' />
      <path className='s-hi' d='M39 42 Q32 31 15.6 7 Q26 19.4 31.6 27.6 Q36.6 34.4 39 42 Z' />
      <path className='s-5' d='M39 42 Q36 34 33 30 Q27.4 22 15.6 7 Q30 20.4 34.6 27 Q38.4 32.4 39 42 Z' />
      <path className='s-line-0' strokeWidth='0.5' d='M39.6 43 Q31 28 15.6 7' />
      <path className='s-line-0' strokeWidth='0.25' strokeOpacity='0.5' d='M30 25 L27.4 26.4 M32.6 29 L30 30.4 M27.4 21.4 L25 22.6 M31.6 26.6 L34 25.4 M34.4 30.6 L36.6 29.6' />
    </>
  );
}

// The chart's grid of latitude and longitude lines
const CHART_GRID = [8, 18, 28, 38, 48].map((x) => `M${x} 0 V60`).concat([10, 20, 30, 40, 50].map((y) => `M0 ${y} H52`)).join(' ');

export function Telescope({ id }) {
  return (
    <>
      <Sky id={id} top='4' bottom='5' />
      <path className='s-line-hi' strokeWidth='0.3' strokeOpacity='0.6' d={CHART_GRID} />
      <path className='s-3' fillOpacity='0.55' d='M0 6 Q10 10 14 18 Q16 26 8 32 Q4 38 0 40 Z M40 44 Q46 40 52 42 V60 H36 Q34 52 40 44 Z' />
      <path className='s-line-0' strokeWidth='0.25' strokeOpacity='0.4' d='M40 50 L6 14 M40 50 L52 30 M40 50 L20 60 M40 50 L52 56' />
      <path className='s-line-gold' strokeWidth='0.9' d='M34 9 L27 30 M34 9 L45 26 M27 30 A20 20 0 0 0 45 26' />
      <path className='s-line-gold' strokeWidth='0.45' d='M34 9 L36.4 28.6 M30 20 L40 18' />
      <rect x='32.4' y='7.4' width='3.2' height='2.4' className='s-hi' />
      <circle cx='34' cy='9' r='1' className='s-gold-dark' />
      <path className='s-0' d='M44 26 L47.6 29.6 L46 31 L42.6 27.6 Z' />
      <g transform='rotate(-24 22 40)'>
        <rect x='5' y='37' width='14' height='5.6' className='s-gold' />
        <rect x='5' y='37' width='2' height='5.6' className='s-gold-dark' />
        <rect x='17' y='37' width='2' height='5.6' className='s-gold-dark' />
        <rect x='19' y='37.8' width='10' height='4' className='s-gold' />
        <rect x='27.6' y='37.8' width='1.4' height='4' className='s-gold-dark' />
        <rect x='29' y='38.4' width='7' height='2.8' className='s-gold' />
        <rect x='36' y='38.6' width='2.2' height='2.4' className='s-0' />
        <ellipse cx='5' cy='39.8' rx='0.9' ry='2.6' className='s-hi' />
        <path className='s-line-hi' strokeWidth='0.35' strokeOpacity='0.7' d='M7.4 38 H16.6 M20 38.7 H27 M30 39.2 H35' />
      </g>
    </>
  );
}

// The bottle lying on its stand, its neck to the right
const BOTTLE = 'M6 30 Q6 22 14 22 H34 Q38 22 40 25 L44 26.4 H48 V33.6 H44 L40 35 Q38 38 34 38 H14 Q6 38 6 30 Z';

export function ShipInBottle({ id }) {
  return (
    <>
      <Sky id={id} top='2' bottom='4' />
      <rect x='5' y='45.6' width='42' height='2.6' className='s-1' />
      <path className='s-0' d='M10 37 H17 L16 45.6 H11 Z M33 37 H40 L39 45.6 H34 Z' />
      <path className='s-hi' fillOpacity='0.22' d={BOTTLE} />
      <path className='s-2' d='M8.4 33 Q16 31 24 33 T38.6 32.6 V35.6 Q37 37.4 34 37.4 H14 Q9 37.4 8.4 33 Z' />
      <path className='s-line-hi' strokeWidth='0.35' strokeOpacity='0.7' d='M12 35 H17 M27 34.6 H32' />
      <path className='s-line-0' strokeWidth='0.4' d='M19 32.4 V23.8 M25.4 32.4 V22.8 M30.6 32.4 V25' />
      <g className='s-hi'>
        <path d='M17 24.6 H21 V27.4 H17 Z M16.6 28.2 H21.4 V31.4 H16.6 Z' />
        <path d='M23.2 23.6 H27.6 V26.8 H23.2 Z M22.8 27.6 H28 V31.4 H22.8 Z' />
        <path d='M31 25.4 L35.4 31.4 H31 Z' />
      </g>
      <path className='s-gold' d='M25.4 22.8 L27.6 23.4 L25.4 24 Z' />
      <path className='s-0' d='M14 32 H34 L32 34.6 H16 Z' />
      <path className='s-line-hi' strokeWidth='0.6' d={BOTTLE} />
      <path className='s-line-hi' strokeWidth='0.8' strokeOpacity='0.8' d='M10 25.4 Q13.6 23.4 20 23.4' />
      <rect x='47.6' y='26.6' width='3.4' height='6.8' rx='0.6' className='s-gold-dark' />
    </>
  );
}
