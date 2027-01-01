import React from 'react';
import { Cloud, Sky } from './ScenePieces';
import { fish, gull, rays, sparkles, tree, waves } from './sceneShapes';

// The postage stamps' scenes by sea (art/StampScene.jsx; 25 Dec 2026, the user: "do all 30"): a
// lighthouse, a tall ship, an ocean liner, a whale's tail, a turtle on a reef, a rowing boat.

export function Lighthouse({ id }) {
  return (
    <>
      <Sky id={id} top='1' bottom='3' />
      <path className='s-hi' d={sparkles([[9, 10, 0.9], [18, 5, 0.7], [44, 32, 0.8], [6, 28, 0.7]])} />
      <path className='s-5' d='M30 16 L54 6 L54 24 Z' fillOpacity='0.4' />
      <path className='s-5' d='M30 16 L-2 11 L-2 19 Z' fillOpacity='0.2' />
      <path className='s-2' d={waves(44, 0.9, 9)} />
      <path className='s-1' d={waves(51, 1, 11)} />
      <path className='s-0' d='M12 60 L15 46 L20 41.6 L36 41 L41 47 L44 60 Z' />
      <path className='s-hi' d='M26.4 41.6 L27.6 20 H32.4 L33.6 41.6 Z' />
      <path className='s-2' d='M27.27 26 H32.73 L32.9 29 H27.1 Z M26.88 33 H33.12 L33.29 36 H26.71 Z' />
      <rect x='29' y='38.4' width='2' height='3.2' className='s-1' />
      <circle cx='30' cy='16.6' r='4.6' className='s-gold' fillOpacity='0.25' />
      <rect x='26.6' y='18.6' width='6.8' height='1.6' className='s-0' />
      <rect x='28.2' y='14.6' width='3.6' height='4' className='s-gold' />
      <path className='s-0' d='M27.6 14.8 L30 11.8 L32.4 14.8 Z' />
      <circle cx='30' cy='11.6' r='0.5' className='s-0' />
      <path className='s-line-hi' strokeWidth='0.5' d='M14 46 q2 -1 4 0 M38 47 q2 -1 4 0 M6 52 q2 -1 4 0 M44 53 q2 -1 4 0' />
    </>
  );
}

export function TallShip({ id }) {
  return (
    <>
      <Sky id={id} />
      <circle cx='43' cy='11' r='4' className='s-hi' />
      <Cloud x={10} y={20} s={0.7} tone='s-5' />
      <path className='s-2' d={waves(44, 0.8, 9)} />
      <path className='s-1' d={waves(50, 1, 11)} />
      <path className='s-line-0' strokeWidth='0.7' d='M18 42 V16 M26 42 V10 M34 42 V17 M40 41 L48 38' />
      <g className='s-5'>
        <path d='M15 18 Q18 17.4 21 18 Q21.8 21.5 21 25 Q18 24.4 15 25 Q14.2 21.5 15 18 Z' />
        <path d='M14.6 26.4 Q18 25.8 21.4 26.4 Q22.2 30.5 21.4 34.6 Q18 34 14.6 34.6 Q13.8 30.5 14.6 26.4 Z' />
        <path d='M30.4 19 Q34 18.4 37.6 19 Q38.4 22.5 37.6 26 Q34 25.4 30.4 26 Q29.6 22.5 30.4 19 Z' />
        <path d='M30 27.4 Q34 26.8 38 27.4 Q38.8 31.5 38 35.6 Q34 35 30 35.6 Q29.2 31.5 30 27.4 Z' />
      </g>
      <g className='s-hi'>
        <path d='M20.6 12 Q26 11 31.4 12 Q32.4 16.5 31.4 21 Q26 20 20.6 21 Q19.6 16.5 20.6 12 Z' />
        <path d='M19.8 22.4 Q26 21.4 32.2 22.4 Q33.4 28 32.2 33.6 Q26 32.6 19.8 33.6 Q18.6 28 19.8 22.4 Z' />
        <path d='M35 16 L47 40 L36.4 39 Z' fillOpacity='0.9' />
      </g>
      <path className='s-gold' d='M26 9 L30 10 L26 11 Z' />
      <path className='s-0' d='M9 41 L44 41 Q43 45 39 47.6 H14 Q10 45 9 41 Z' />
      <path className='s-line-gold' strokeWidth='0.6' d='M10.4 42.8 H43' />
      <path className='s-line-hi' strokeWidth='0.5' d='M6 47 q2 -1 4 0 M41 48.4 q2 -1 4 0' />
    </>
  );
}

export function Liner({ id }) {
  return (
    <>
      <Sky id={id} />
      <circle cx='44' cy='10' r='3.6' className='s-hi' />
      <path className='s-line-0' strokeWidth='0.45' d={`${gull(31, 9, 0.7)} ${gull(37, 13, 0.5)}`} />
      <g className='s-5'>
        <circle cx='20' cy='18' r='2.2' fillOpacity='0.85' />
        <circle cx='16' cy='14.4' r='2.8' fillOpacity='0.7' />
        <circle cx='11.4' cy='12' r='3' fillOpacity='0.5' />
      </g>
      <path className='s-2' d={waves(42, 0.7, 8)} />
      <path className='s-1' d={waves(49, 1, 10)} />
      <path className='s-0' d='M3 36.6 H49 L46 44 H8 Q5 42 3 36.6 Z' />
      <g className='s-4'>
        {[10, 14, 18, 22, 26, 30, 34, 38, 42].map((x) => (
          <circle key={x} cx={x} cy='39.6' r='0.55' />
        ))}
      </g>
      <path className='s-line-hi' strokeWidth='0.5' d='M7 44.4 H47' />
      <rect x='9' y='32.4' width='34' height='4.4' className='s-hi' />
      <rect x='10' y='33.6' width='32' height='1' className='s-4' />
      <rect x='13' y='28.8' width='26' height='3.8' className='s-5' />
      <rect x='14' y='29.8' width='24' height='0.9' className='s-4' />
      <g className='s-gold'>
        <rect x='17' y='21' width='4.4' height='8' />
        <rect x='24' y='21' width='4.4' height='8' />
        <rect x='31' y='21' width='4.4' height='8' />
      </g>
      <g className='s-0'>
        <rect x='17' y='21' width='4.4' height='1.6' />
        <rect x='24' y='21' width='4.4' height='1.6' />
        <rect x='31' y='21' width='4.4' height='1.6' />
      </g>
      <path className='s-line-0' strokeWidth='0.5' d='M43 32.4 V24 M9 32.4 V27' />
    </>
  );
}

export function Whale({ id }) {
  return (
    <>
      <Sky id={id} />
      <circle cx='38' cy='14' r='7' className='s-hi' fillOpacity='0.9' />
      <Cloud x={10} y={21} s={0.8} tone='s-5' />
      <rect y='34' width='52' height='26' className='s-4' />
      <path className='s-2' d={waves(38, 0.7, 8)} />
      <path className='s-1' d={waves(48, 1, 10)} />
      <path
        className='s-0'
        d='M26 46 C25.4 41 24.8 37.6 23.4 34.6 C19.6 33.8 14 31.6 10.6 27.6 C15 28.6 19.4 28.8 22.6 30.6 C24.4 29.2 25.4 27.4 26 25.4 C26.6 27.4 27.6 29.2 29.4 30.6 C32.6 28.8 37 28.6 41.4 27.6 C38 31.6 32.4 33.8 28.6 34.6 C27.2 37.6 26.6 41 26 46 Z'
      />
      <g className='s-hi'>
        <circle cx='11.4' cy='29.8' r='0.5' />
        <circle cx='12.6' cy='32' r='0.4' />
        <circle cx='40.6' cy='29.8' r='0.5' />
        <circle cx='39.4' cy='32' r='0.4' />
        <circle cx='12' cy='34.6' r='0.35' />
        <path d='M18 45 q2 -1.6 3 0 Z M31 45 q1 -1.6 3 0 Z' />
      </g>
      <ellipse cx='26' cy='45.8' rx='8' ry='1.6' fill='none' className='s-line-hi' strokeWidth='0.6' />
    </>
  );
}

export function Turtle({ id }) {
  return (
    <>
      <Sky id={id} top='3' bottom='1' />
      <path className='s-ray' d={rays(26, -12, 16, 90)} />
      <path className='s-1' d='M0 52 Q14 48 26 51 T52 50 V60 H0 Z' />
      <path className='s-line-gold' strokeWidth='1.1' d='M8 52 V45 M8 48 L5 45 M8 47 L11 43.6' />
      <path className='s-line-hi' strokeWidth='1' strokeOpacity='0.8' d='M44 51 V44 M44 47 L47 44.6 M44 46 L41.4 43' />
      <circle cx='34' cy='50.4' r='2.2' className='s-gold-dark' />
      <circle cx='37' cy='51.4' r='1.6' className='s-gold-dark' />
      <path className='s-line-hi' strokeWidth='0.8' strokeOpacity='0.55' d='M22 52 Q20 48 22 45 Q24 42 22 39 M27 52 Q29 48 27.4 45' />
      <path className='s-hi' fillOpacity='0.85' d={`${fish(7, 14, 0.6)} ${fish(41, 9, 0.5)} ${fish(9, 37, 0.5)}`} />
      <g className='s-0'>
        <path d='M30 22 Q38 16 41 20 Q36 22 32 26 Z' />
        <path d='M30 32 Q38 36 40 33 Q35 31 32 28 Z' />
        <path d='M18 24 Q13 20 12 23 Q15 25 18 27 Z' />
        <path d='M18 30 Q13 34 12 31.4 Q15 29.4 18 28 Z' />
        <ellipse cx='36.4' cy='27' rx='3' ry='2.2' />
      </g>
      <circle cx='37.6' cy='26.4' r='0.45' className='s-hi' />
      <ellipse cx='25' cy='27' rx='9' ry='6.6' className='s-2' />
      <path
        className='s-line-hi'
        strokeWidth='0.5'
        strokeOpacity='0.7'
        d='M22.4 24.4 H27.6 L29.4 27 L27.6 29.6 H22.4 L20.6 27 Z M22.4 24.4 L20.6 21.6 M27.6 24.4 L29.4 21.6 M29.4 27 H33.6 M27.6 29.6 L29.4 32.4 M22.4 29.6 L20.6 32.4 M20.6 27 H16.4'
      />
      <g fill='none' className='s-line-hi' strokeWidth='0.35'>
        <circle cx='40' cy='22' r='0.6' />
        <circle cx='41.4' cy='18.6' r='0.8' />
        <circle cx='40.6' cy='15' r='0.5' />
      </g>
    </>
  );
}

export function RowingBoat({ id }) {
  return (
    <>
      <Sky id={id} top='3' bottom='5' />
      <circle cx='26' cy='37' r='7' className='s-gold' />
      <rect y='31' width='52' height='3' className='s-hi' fillOpacity='0.25' />
      <path className='s-2' d='M0 37 Q8 33 16 35 Q24 32 34 35 Q44 33 52 36 V38 H0 Z' />
      <path className='s-1' d={`${tree(6, 36, 3.6)} ${tree(9, 35.6, 3)} ${tree(44, 35.4, 3.4)} ${tree(47, 36, 3.8)}`} />
      <rect y='37.6' width='52' height='22.4' className='s-4' />
      <path className='s-gold' fillOpacity='0.85' d='M21 40 H31 V40.8 H21 Z M22.5 42.4 H29.5 V43.1 H22.5 Z M24 44.8 H28 V45.4 H24 Z' />
      <path className='s-line-hi' strokeWidth='0.45' strokeOpacity='0.7' d='M4 41 H12 M38 42 H48 M6 47 H14 M36 50 H44' />
      <path className='s-2' fillOpacity='0.5' d='M15 51.4 Q26 54.4 37 51.4 Q26 56 15 51.4 Z' />
      <path className='s-line-0' strokeWidth='0.6' d='M20 46 L10 51.6 M32 46 L42 51.6' />
      <path className='s-0' d='M13 50.4 Q26 55 39 50.4 L37 48.4 H15 Z' />
      <path className='s-0' d='M24.6 48.4 V45 Q24.6 43.6 26 43.6 Q27.4 43.6 27.4 45 V48.4 Z' />
      <circle cx='26' cy='42.4' r='1.1' className='s-0' />
      <path className='s-line-0' strokeWidth='0.6' d='M3 60 V50 M5 60 V52 M7 60 V49' />
      <g className='s-0'>
        <ellipse cx='3' cy='50' rx='0.6' ry='1.4' />
        <ellipse cx='7' cy='49' rx='0.6' ry='1.4' />
      </g>
    </>
  );
}
