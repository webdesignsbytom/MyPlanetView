import React from 'react';
import { Camel, Cloud, Sky } from './ScenePieces';
import { arcBand, gull, sparkles, tree, waves } from './sceneShapes';

// The postage stamps' nature scenes (art/StampScene.jsx; 25 Dec 2026, the user: "do all 30"): a
// palm island, desert dunes, a waterfall, a volcano, the northern lights, a campfire, a rainbow.

export function PalmIsland({ id }) {
  return (
    <>
      <Sky id={id} top='3' bottom='5' />
      <circle cx='31' cy='31' r='9' className='s-gold' />
      <path className='s-line-0' strokeWidth='0.45' d={`${gull(36, 14, 0.7)} ${gull(42, 19, 0.5)}`} />
      <rect y='38' width='52' height='22' className='s-2' />
      <path className='s-gold' fillOpacity='0.7' d='M24 40 H38 V40.8 H24 Z M26 42.4 H36 V43 H26 Z M28 44.8 H34 V45.3 H28 Z' />
      <path className='s-1' d={waves(48, 0.8, 10)} />
      <path className='s-0' d='M6 44 Q22 35 40 44 Z' />
      <path className='s-line-0' strokeWidth='1.4' d='M20 41 Q18 31 24 22' />
      <g className='s-0'>
        <path d='M24 22 Q17 16 10 20 Q17 18.6 24 22.4 Z' />
        <path d='M24 22 Q22 14 15 12 Q21 15.4 23.6 22.4 Z' />
        <path d='M24 22 Q29 15 36 15.4 Q29 17 24.4 22.4 Z' />
        <path d='M24 22 Q32 20 37 25 Q31 22 24 22.6 Z' />
        <path d='M24 22 Q19 24 15 30 Q19 25.4 24 22.6 Z' />
      </g>
    </>
  );
}

export function Desert({ id }) {
  return (
    <>
      <Sky id={id} />
      <circle cx='38' cy='15' r='6' className='s-gold' />
      <path className='s-4' d='M0 38 Q14 30 28 37 Q40 42 52 33 V60 H0 Z' />
      <path className='s-2' d='M0 46 Q16 38 32 44 Q44 48 52 42 V60 H0 Z' />
      <Camel x={9} y={42.6} s={0.85} />
      <Camel x={16} y={41.6} s={0.85} />
      <Camel x={23} y={41.7} s={0.85} />
      <path className='s-1' d='M0 54 Q22 48 52 56 V60 H0 Z' />
    </>
  );
}

export function Waterfall({ id }) {
  return (
    <>
      <Sky id={id} />
      <Cloud x={20} y={7} s={0.7} tone='s-5' />
      <path className='s-2' d='M12 14 H40 V48 H12 Z' />
      <path className='s-hi' d='M21 16 Q26 15 31 16 L32 46 H20 Z' />
      <path className='s-line-hi' strokeWidth='0.4' strokeOpacity='0.6' d='M23 17 V45 M26 16.4 V45 M29 17 V45' />
      <rect x='20' y='15' width='12' height='1.6' rx='0.8' className='s-1' />
      <path className='s-1' d='M-1 6 L13 9 L16 22 L13 36 L17 60 H-1 Z' />
      <path className='s-0' d='M53 5 L39 8 L36 20 L39 34 L35 60 H53 Z' />
      <ellipse cx='26' cy='48.4' rx='10' ry='3' className='s-4' />
      <g className='s-hi' fillOpacity='0.5'>
        <circle cx='21' cy='46.6' r='2.4' />
        <circle cx='26' cy='46' r='2.8' />
        <circle cx='31' cy='46.6' r='2.4' />
      </g>
      <path className='s-4' d='M20 50 Q24 55 22 60 H32 Q30 55 33 50 Z' />
      <path className='s-line-hi' strokeWidth='0.4' d='M24 53 h3 M25 57 h3' />
      <path className='s-0' d={`${tree(44, 7.6, 5)} ${tree(48, 7, 6)} ${tree(6, 40, 5)} M14 52 Q17 49 20 52 Z M33 52 Q36 49.6 38 52 Z`} />
    </>
  );
}

export function Volcano({ id }) {
  return (
    <>
      <Sky id={id} />
      <g className='s-5'>
        <circle cx='27' cy='15' r='3' fillOpacity='0.9' />
        <circle cx='31' cy='11' r='3.6' fillOpacity='0.85' />
        <circle cx='37' cy='8' r='4' fillOpacity='0.75' />
        <circle cx='44' cy='6' r='4.2' fillOpacity='0.6' />
      </g>
      <g className='s-4'>
        <circle cx='29' cy='13.4' r='2' />
        <circle cx='35' cy='10' r='2.4' />
      </g>
      <path className='s-2' d={waves(44, 0.8, 9)} />
      <path className='s-1' d={waves(51, 1, 11)} />
      <path className='s-5' d='M3 46 Q26 43 49 46 V47.4 Q26 45 3 47.4 Z' />
      <path className='s-1' d='M5 46 L19 23 Q22 20.4 26 20.6 Q30 20.4 33 23 L47 46 Z' />
      <path className='s-0' fillOpacity='0.5' d='M26 20.6 Q30 20.4 33 23 L47 46 H30 L28 32 Z' />
      <ellipse cx='26' cy='21.2' rx='5' ry='1.2' className='s-0' />
      <ellipse cx='26' cy='21' rx='4' ry='1.6' className='s-gold' fillOpacity='0.55' />
      <path className='s-line-gold' strokeWidth='0.9' d='M24 22 L22.6 27 L24 26.4 L23 32 M28.6 22 L30 26 L29 29' />
    </>
  );
}

export function Aurora({ id }) {
  return (
    <>
      <Sky id={id} top='1' bottom='3' />
      <path className='s-hi' d={sparkles([[11, 6, 0.8], [20, 4, 0.6], [46, 6, 0.9], [40, 30, 0.6], [6, 31, 0.7]])} />
      <path className='s-5' fillOpacity='0.5' d='M-2 22 C10 10 20 26 32 14 C40 6 48 10 54 6 V12 C46 16 40 14 32 22 C20 34 10 18 -2 30 Z' />
      <path className='s-4' fillOpacity='0.45' d='M-2 30 C8 22 18 34 30 24 C38 18 46 22 54 16 V20 C46 26 38 24 30 30 C18 40 8 28 -2 36 Z' />
      <path className='s-line-hi' strokeWidth='0.3' strokeOpacity='0.35' d='M8 18 V26 M14 16 V25 M22 18 V27 M30 16 V24 M38 12 V20 M46 10 V18' />
      <path className='s-2' d='M0 42 L8 36 L14 39 L22 33 L30 39 L38 35 L46 39 L52 36 V60 H0 Z' />
      <path className='s-5' d='M0 46 Q18 40 34 45 Q44 48 52 44 V60 H0 Z' />
      <path className='s-hi' d='M0 52 Q22 48 52 53 V60 H0 Z' />
      <path className='s-0' d={`${tree(6, 47, 7)} ${tree(11, 46, 8)} ${tree(47, 46.4, 6)}`} />
      <circle cx='34.2' cy='45.6' r='2.6' className='s-gold' fillOpacity='0.2' />
      <rect x='30' y='42.6' width='11' height='6.6' className='s-0' />
      <rect x='38' y='37.6' width='1.8' height='3.6' className='s-0' />
      <path className='s-hi' d='M28.6 43.4 L35.5 37.6 L42.4 43.4 Z' />
      <rect x='29.4' y='43.4' width='12.2' height='0.6' className='s-1' />
      <rect x='33' y='44.6' width='2.4' height='2' className='s-gold' />
      <rect x='37.4' y='45' width='2.2' height='4.2' className='s-1' />
      <g className='s-4' fillOpacity='0.6'>
        <circle cx='39.6' cy='35.4' r='1' />
        <circle cx='41' cy='33.4' r='1.3' />
      </g>
    </>
  );
}

export function Campfire({ id }) {
  return (
    <>
      <Sky id={id} top='1' bottom='3' />
      <defs>
        <clipPath id={`${id}m`}>
          <circle cx='44' cy='10' r='5' />
        </clipPath>
      </defs>
      <path className='s-hi' d={sparkles([[13, 7, 0.8], [22, 11, 0.6], [30, 4, 0.7], [8, 22, 0.6], [48, 22, 0.7]])} />
      <path className='s-hi' clipPath={`url(#${id}m)`} fillRule='evenodd' d='M38 4 H50 V16 H38 Z M50.6 8.6 A4.4 4.4 0 1 0 41.8 8.6 A4.4 4.4 0 1 0 50.6 8.6 Z' />
      <path className='s-2' d='M0 40 L10 32 L18 37 L28 30 L38 36 L46 32 L52 35 V60 H0 Z' />
      <circle cx='38' cy='45' r='7' className='s-gold' fillOpacity='0.18' />
      <path className='s-0' d='M0 48 Q26 45 52 48 V60 H0 Z' />
      <path className='s-0' d={`${tree(4, 48, 9)} ${tree(48, 48, 10)} ${tree(44, 47.4, 7)}`} />
      <path className='s-4' d='M8 49 L19 33 L30 49 Z' />
      <path className='s-1' d='M19 33 L16 49 H22 Z' />
      <path className='s-gold' fillOpacity='0.55' d='M19 37 L17.2 49 H20.8 Z' />
      <path className='s-line-0' strokeWidth='0.5' d='M19 33 L18.4 31.4 M19 33 L19.8 31.4' />
      <path className='s-1' d='M33.6 48.6 L42 46.6 L42.4 47.6 L34 49.6 Z M34 46.6 L42.4 48.6 L42 49.6 L33.6 47.6 Z' />
      <path className='s-gold' d='M38 39 Q34.6 43.6 35.6 46.4 Q37.6 48.2 40.2 46.6 Q41.4 43.4 38 39 Z' />
      <path className='s-hi' d='M38 42.4 Q36.6 44.6 37.2 46 Q38.2 46.8 39.2 46 Q39.8 44.4 38 42.4 Z' />
      <g className='s-gold'>
        <circle cx='40' cy='37' r='0.35' />
        <circle cx='36.6' cy='36' r='0.35' />
        <circle cx='39.2' cy='34.4' r='0.3' />
      </g>
    </>
  );
}

export function Rainbow({ id }) {
  return (
    <>
      <Sky id={id} />
      <path className='s-hi' d={arcBand(26, 46, 23, 21)} />
      <path className='s-gold' d={arcBand(26, 46, 21, 19)} />
      <path className='s-5' d={arcBand(26, 46, 19, 17)} />
      <path className='s-4' d={arcBand(26, 46, 17, 15)} />
      <Cloud x={0} y={40} s={1} tone='s-hi' />
      <Cloud x={41} y={40} s={1} tone='s-hi' />
      <path className='s-2' d='M0 44 Q14 36 28 43 Q40 48 52 41 V60 H0 Z' />
      <path className='s-line-hi' strokeWidth='0.4' strokeOpacity='0.4' d='M4 46 Q14 42 24 46 M8 49 Q18 45 30 49' />
      <rect x='14' y='47' width='5' height='3.4' className='s-hi' />
      <path className='s-0' d='M13.4 47.2 L16.5 44.6 L19.6 47.2 Z' />
      <path className='s-1' d='M0 52 Q18 46 34 51 Q44 54 52 50 V60 H0 Z' />
      <g className='s-0'>
        <circle cx='40' cy='46' r='2' />
        <circle cx='43.4' cy='46.6' r='1.6' />
        <rect x='39.6' y='47.4' width='0.8' height='2.4' />
        <rect x='43' y='47.6' width='0.8' height='2' />
      </g>
    </>
  );
}
