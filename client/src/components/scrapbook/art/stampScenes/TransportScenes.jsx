import React from 'react';
import { Cloud, Sky } from './ScenePieces';
import { gull, sparkles, tree, waves } from './sceneShapes';

// The postage stamps' scenes by land and air (art/StampScene.jsx; 25 Dec 2026, the user: "do all
// 30"): a steam train, a propeller plane, an airship, a seaplane, a car, a bicycle, a cable car.

const ARCHES = [4, 16, 28, 40].map((x) => `M${x} 60 V46 A4 4 0 0 1 ${x + 8} 46 V60 Z`).join(' ');

export function Train({ id }) {
  return (
    <>
      <Sky id={id} />
      <circle cx='43' cy='10' r='4' className='s-hi' />
      <path className='s-4' d='M0 34 L8 27 L15 31 L24 24 L33 30 L41 25 L52 31 V60 H0 Z' />
      <path className='s-5' d='M0 52 Q26 49 52 52 V60 H0 Z' />
      <g className='s-hi'>
        <circle cx='13' cy='22' r='2' fillOpacity='0.9' />
        <circle cx='17' cy='18.5' r='2.6' fillOpacity='0.8' />
        <circle cx='23' cy='16' r='3' fillOpacity='0.7' />
        <circle cx='30' cy='14.5' r='3.2' fillOpacity='0.55' />
        <circle cx='37' cy='14' r='2.6' fillOpacity='0.4' />
      </g>
      <path className='s-2' fillRule='evenodd' d={`M-1 36 H53 V60 H-1 Z ${ARCHES}`} />
      <rect x='-1' y='35.4' width='54' height='1.2' className='s-1' />
      <rect x='8' y='30' width='12' height='5' rx='1.2' className='s-1' />
      <rect x='10' y='26.5' width='2.4' height='4' className='s-0' />
      <rect x='9.4' y='25.8' width='3.6' height='1.2' className='s-0' />
      <circle cx='15.5' cy='30' r='1.3' className='s-1' />
      <rect x='19' y='27' width='7' height='8.4' className='s-0' />
      <rect x='21' y='28.4' width='3' height='2.6' className='s-gold' />
      <rect x='18.4' y='26.2' width='8.2' height='1.2' className='s-0' />
      <path className='s-0' d='M8 35 L5.6 36 H8 Z' />
      <rect x='27.5' y='29' width='11' height='6.4' rx='0.8' className='s-4' />
      <rect x='39.5' y='29' width='11' height='6.4' rx='0.8' className='s-4' />
      <path className='s-1' d='M29 30.4 h1.8 v2 h-1.8 Z M31.8 30.4 h1.8 v2 h-1.8 Z M34.6 30.4 h1.8 v2 h-1.8 Z M41 30.4 h1.8 v2 h-1.8 Z M43.8 30.4 h1.8 v2 h-1.8 Z M46.6 30.4 h1.8 v2 h-1.8 Z' />
      <g className='s-0'>
        <circle cx='11' cy='35.6' r='1.7' />
        <circle cx='15.5' cy='35.6' r='1.7' />
        <circle cx='22.5' cy='35.6' r='1.7' />
        <circle cx='30' cy='35.8' r='1.3' />
        <circle cx='36' cy='35.8' r='1.3' />
        <circle cx='42' cy='35.8' r='1.3' />
        <circle cx='48' cy='35.8' r='1.3' />
      </g>
      <g className='s-hi'>
        <circle cx='11' cy='35.6' r='0.5' />
        <circle cx='15.5' cy='35.6' r='0.5' />
        <circle cx='22.5' cy='35.6' r='0.5' />
      </g>
    </>
  );
}

export function Plane({ id }) {
  return (
    <>
      <Sky id={id} />
      <circle cx='42' cy='11' r='4' className='s-hi' />
      <g className='s-4'>
        {[0, 8, 16, 24, 32, 40, 48].map((x, i) => (
          <circle key={x} cx={x + 2} cy={45 - (i % 2) * 1.5} r='5' />
        ))}
        <rect x='-2' y='45' width='56' height='15' />
      </g>
      <g className='s-5'>
        {[-2, 6, 14, 22, 30, 38, 46].map((x, i) => (
          <circle key={x} cx={x + 2} cy={50 - (i % 2) * 1.2} r='4.6' />
        ))}
        <rect x='-2' y='50' width='56' height='10' />
      </g>
      <g className='s-hi'>
        {[2, 10, 18, 26, 34, 42, 50].map((x, i) => (
          <circle key={x} cx={x} cy={55.4 - (i % 2)} r='4' />
        ))}
        <rect x='-2' y='55.4' width='56' height='5' />
      </g>
      <path className='s-line-hi' strokeWidth='0.6' strokeOpacity='0.8' d='M2 22 H8 M0 26 H7 M3 30 H9' />
      <rect x='19' y='18.4' width='17' height='2.2' rx='1.1' className='s-2' />
      <path className='s-line-0' strokeWidth='0.6' d='M23 20.6 V24 M32 20.6 V24 M25 28.6 L24 32 M31 28.4 L32 32' />
      <path className='s-1' d='M12.4 25 L9.4 18.6 L13.8 18.6 L17.6 23.4 Z' />
      <path className='s-1' d='M11 25.6 Q13 23 21 23 L37 23.6 Q41.5 24.2 41.5 25.8 Q41.5 27.4 37 28 L21 28.6 Q13 28.4 11 25.6 Z' />
      <path className='s-2' d='M10 26 L17 26.4 L16 27.6 L10.4 27.2 Z' />
      <path className='s-2' d='M21 27.4 H35 L34 29.6 H22 Z' />
      <path className='s-0' d='M25 23.2 Q26.5 20.8 29 23.3 Z' />
      <rect x='30' y='25' width='5' height='1' className='s-gold' />
      <circle cx='41.6' cy='25.8' r='1.1' className='s-0' />
      <ellipse cx='42.4' cy='25.8' rx='0.7' ry='5' className='s-hi' fillOpacity='0.55' />
      <circle cx='24' cy='32.6' r='1.3' className='s-0' />
      <circle cx='32' cy='32.6' r='1.3' className='s-0' />
    </>
  );
}

export function Airship({ id }) {
  return (
    <>
      <Sky id={id} top='1' bottom='3' />
      <defs>
        <clipPath id={`${id}c`}>
          <ellipse cx='24' cy='30' rx='16' ry='6.2' />
        </clipPath>
      </defs>
      <path className='s-hi' d={sparkles([[8, 14, 1], [17, 6, 0.8], [46, 32, 1], [8, 36, 0.8], [29, 5, 0.7]])} />
      <circle cx='36' cy='17' r='10' className='s-5' />
      <g className='s-4'>
        <circle cx='32' cy='14' r='1.8' />
        <circle cx='39' cy='21' r='2.4' />
        <circle cx='40' cy='13' r='1.2' />
      </g>
      <path className='s-2' d='M9 30 L4.5 24.5 L9.5 26.4 Z M9 30 L4.5 35.5 L9.5 33.6 Z' />
      <ellipse cx='24' cy='30' rx='16' ry='6.2' className='s-4' />
      <g clipPath={`url(#${id}c)`}>
        <rect x='8' y='31.4' width='32' height='5' className='s-2' fillOpacity='0.55' />
        <path className='s-line-hi' strokeWidth='0.4' strokeOpacity='0.7' d='M14 23.8 Q12 30 14 36.2 M24 23.8 V36.2 M34 23.8 Q36 30 34 36.2' />
      </g>
      <path className='s-line-0' strokeWidth='0.4' d='M21.5 35.8 L19.5 34.8 M26.5 35.8 L28.5 34.8' />
      <rect x='20.5' y='35.6' width='7' height='2.6' rx='1' className='s-1' />
      <path className='s-gold' d='M22 36.4 h0.9 v0.9 h-0.9 Z M23.9 36.4 h0.9 v0.9 h-0.9 Z M25.8 36.4 h0.9 v0.9 h-0.9 Z' />
      <Cloud x={3} y={48} s={1.2} tone='s-2' />
      <Cloud x={32} y={51} s={1.3} tone='s-2' />
      <path className='s-2' d='M0 53 Q26 50 52 54 V60 H0 Z' />
      <path className='s-1' d='M0 57 Q26 55 52 58 V60 H0 Z' />
    </>
  );
}

export function Seaplane({ id }) {
  return (
    <>
      <Sky id={id} />
      <circle cx='42' cy='12' r='4' className='s-hi' />
      <path className='s-4' d='M0 36 L6 31 L12 33 L18 29 L24 34 L26 38 H0 Z' />
      <rect y='38' width='52' height='22' className='s-4' />
      <path className='s-2' d={waves(43, 0.8, 8)} />
      <path className='s-1' d={waves(50, 1, 10)} />
      <path className='s-line-hi' strokeWidth='0.5' strokeOpacity='0.6' d='M14 39.4 H30 M18 41 H28' />
      <rect x='16' y='23' width='22' height='2' rx='1' className='s-2' />
      <path className='s-line-0' strokeWidth='0.5' d='M22 25 L21 27.6 M31 25 L32 27.6 M20 31.4 L19.4 35 M32 31.2 L32.6 35' />
      <path className='s-1' d='M38 27.4 L40.4 21.8 L42.6 22 L41.6 27.6 Z' />
      <path className='s-1' d='M14 30 Q15 27.6 20 27.4 L34 27.6 Q38 27.8 40 26 L41.4 26.4 Q40.6 30 36 31 L20 31.4 Q15 31.4 14 30 Z' />
      <rect x='18' y='28.4' width='3' height='1.2' className='s-5' />
      <rect x='23' y='29.2' width='9' height='0.8' className='s-gold' />
      <ellipse cx='13.4' cy='29.6' rx='0.6' ry='3.8' className='s-hi' fillOpacity='0.55' />
      <path className='s-0' d='M15 35 H36 Q37 36.6 34 37 H16 Q14.6 36.4 15 35 Z' />
      <path className='s-hi' d='M36 37 q3 -1 6 0 q-3 0.8 -6 0 Z' />
      <circle cx='37' cy='36' r='0.5' className='s-hi' />
      <circle cx='39' cy='35.4' r='0.4' className='s-hi' />
    </>
  );
}

export function Car({ id }) {
  return (
    <>
      <Sky id={id} />
      <circle cx='40' cy='11' r='4.4' className='s-hi' />
      <path className='s-line-0' strokeWidth='0.5' d={`${gull(22, 14, 0.8)} ${gull(29, 10, 0.6)}`} />
      <path className='s-4' d='M20 30 H52 V60 H20 Z' />
      <path className='s-line-hi' strokeWidth='0.5' d='M30 36 h6 M40 40 h8 M28 44 h5 M42 47 h6' />
      <path className='s-2' d='M0 22 Q10 22 18 30 Q24 38 30 60 H0 Z' />
      <path className='s-5' d='M-2 60 C8 54 26 54 24 46 C22 40 34 36 54 35 L54 38 C38 39 27 41 28 46 C30 56 12 58 6 60 Z' />
      <path className='s-line-0' strokeWidth='0.5' strokeDasharray='1.5 1.5' strokeOpacity='0.6' d='M2 60 C14 56 26 55 26 46 C25.5 40 36 37.5 54 36.5' />
      <path className='s-1' d='M6 54.6 L7.6 51.4 Q8.4 50.4 10 50.2 L13 50 L15.6 47.6 L21 47.6 L23.4 50 L27 50.4 Q29 50.8 29.4 52.4 L29.4 54.6 Z' />
      <path className='s-4' d='M16 48.4 L20.6 48.4 L22.2 50 L14.6 50 Z' />
      <rect x='8' y='52' width='20' height='0.6' className='s-gold' />
      <circle cx='29' cy='52.4' r='0.6' className='s-gold' />
      <circle cx='11' cy='54.8' r='2' className='s-0' />
      <circle cx='25' cy='54.8' r='2' className='s-0' />
      <circle cx='11' cy='54.8' r='0.7' className='s-hi' />
      <circle cx='25' cy='54.8' r='0.7' className='s-hi' />
    </>
  );
}

const SPOKES = (x, y) => `M${x} ${y - 6.4} V${y + 6.4} M${x - 6.4} ${y} H${x + 6.4} M${x - 4.5} ${y - 4.5} L${x + 4.5} ${y + 4.5} M${x + 4.5} ${y - 4.5} L${x - 4.5} ${y + 4.5}`;

export function Bicycle({ id }) {
  return (
    <>
      <Sky id={id} />
      <circle cx='42' cy='12' r='4' className='s-hi' />
      <Cloud x={14} y={18} s={0.8} tone='s-5' />
      <path className='s-4' d='M0 40 Q16 34 30 38 T52 36 V60 H0 Z' />
      <path className='s-2' d='M0 47 H52 V60 H0 Z' />
      <path className='s-1' d='M0 47 Q6 42 12 46 Q18 41 24 46 Q30 42 36 46 Q42 41 48 46 Q51 44 52 45 V48 H0 Z' />
      <path className='s-line-hi' strokeWidth='0.25' strokeOpacity='0.7' d={`${SPOKES(14, 47)} ${SPOKES(38, 47)}`} />
      <circle cx='14' cy='47' r='6.4' fill='none' className='s-line-0' strokeWidth='1.1' />
      <circle cx='38' cy='47' r='6.4' fill='none' className='s-line-0' strokeWidth='1.1' />
      <path className='s-line-0' strokeWidth='0.9' d='M14 47 L22 47 L32 37.6 L20 37.6 Z M22 47 L18.8 34.4 M32 37.6 L38 47 M32 37.6 L33 33.6 M31 33.4 H35.6' />
      <path className='s-0' d='M16.6 33.6 H21.4 Q21 34.8 19 34.8 Q17 34.8 16.6 33.6 Z' />
      <rect x='33.4' y='33.8' width='8' height='5' rx='1' className='s-4' />
      <path className='s-line-0' strokeWidth='0.35' strokeOpacity='0.6' d='M34.4 35.4 H40.4 M34.4 37 H40.4 M36 33.8 V38.8 M38.4 33.8 V38.8' />
      <path className='s-2' d='M36 33.6 q-1.6 -0.4 -2 -1.8 q1.4 0.2 2 1.8 Z M39.4 33.6 q1.6 -0.4 2 -1.8 q-1.4 0.2 -2 1.8 Z' />
      <circle cx='35' cy='32.4' r='1.4' className='s-gold' />
      <circle cx='37.6' cy='31.6' r='1.6' className='s-hi' />
      <circle cx='40' cy='32.6' r='1.3' className='s-gold' />
      <circle cx='37.6' cy='31.6' r='0.5' className='s-gold' />
    </>
  );
}

export function CableCar({ id }) {
  return (
    <>
      <Sky id={id} />
      <Cloud x={20} y={10} s={0.8} tone='s-5' />
      <path className='s-4' d='M14 60 L22 34 L28 38 L34 30 L40 60 Z' />
      <path className='s-2' d='M-1 60 V20 L8 12 L14 20 L20 34 L24 60 Z' />
      <path className='s-hi' d='M8 12 L5.6 15.4 L7.2 15 L8.4 16.2 L9.8 15 L11 16 Z' />
      <path className='s-1' d='M53 60 V16 L45 10 L39 20 L32 34 L30 60 Z' />
      <path className='s-hi' d='M45 10 L42.6 13.4 L44 13 L45.2 14 L46.4 13 L47.6 13.6 Z' />
      <path className='s-0' d={`${tree(4, 58, 6)} ${tree(9, 59, 5)} ${tree(44, 58, 6)} ${tree(49, 59, 7)}`} />
      <path className='s-line-0' strokeWidth='0.45' d='M0 13 L52 27' />
      <path className='s-line-0' strokeWidth='0.35' strokeOpacity='0.7' d='M0 14.6 L52 28.6' />
      <path className='s-line-0' strokeWidth='0.6' d='M27 20.3 V25' />
      <rect x='25.4' y='19.2' width='3.2' height='1.6' rx='0.6' className='s-0' />
      <rect x='21.4' y='25' width='11.2' height='9' rx='1.6' className='s-gold' />
      <rect x='21' y='24.4' width='12' height='1.6' rx='0.8' className='s-gold-dark' />
      <path className='s-1' d='M22.8 27 h2.4 v3 h-2.4 Z M25.8 27 h2.4 v3 h-2.4 Z M28.8 27 h2.4 v3 h-2.4 Z' />
      <rect x='21.4' y='32' width='11.2' height='1' className='s-gold-dark' />
    </>
  );
}
