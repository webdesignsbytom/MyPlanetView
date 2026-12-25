import React from 'react';
import { Cloud, Sky } from './ScenePieces';
import { gull, sparkles, tree, waves } from './sceneShapes';

// More postage stamp scenes by land, sea and air (art/StampScene.jsx; 25 Dec 2026, the user: "we
// need more ideas for decorative stamps", then "do all of them"): a paddle steamer, a tram, a
// camper van, a gondola, a dog sled, a rocket, two racing yachts, a carrier pigeon.

export function PaddleSteamer({ id }) {
  return (
    <>
      <Sky id={id} top='3' bottom='5' />
      <circle cx='40' cy='12' r='4.4' className='s-hi' />
      <Cloud x={5} y={17} s={0.7} tone='s-5' />
      <path className='s-2' d='M0 36 Q10 31 20 34 T40 32 T52 34 V38 H0 Z' />
      <path className='s-1' d={`${tree(4, 36.4, 4)} ${tree(8, 35.6, 3.2)} ${tree(47, 34.6, 4)}`} />
      <rect y='37' width='52' height='23' className='s-4' />
      <path className='s-line-hi' strokeWidth='0.45' strokeOpacity='0.7' d='M3 51 H12 M38 53 H48 M17 56 H29' />
      <g className='s-5'>
        <circle cx='21.6' cy='14.6' r='1.8' fillOpacity='0.9' />
        <circle cx='18.4' cy='11.4' r='2.4' fillOpacity='0.7' />
        <circle cx='14.4' cy='8.8' r='2.8' fillOpacity='0.5' />
      </g>
      <rect x='20.4' y='16.6' width='2.4' height='13.4' className='s-0' />
      <rect x='25.4' y='16.6' width='2.4' height='13.4' className='s-0' />
      <rect x='20' y='16.6' width='3.2' height='1.4' className='s-gold' />
      <rect x='25' y='16.6' width='3.2' height='1.4' className='s-gold' />
      <rect x='13.6' y='29.6' width='20' height='4' className='s-5' />
      <path className='s-line-0' strokeWidth='0.4' d='M13.6 29.8 H33.6' />
      <rect x='9.6' y='33.4' width='28' height='5.4' className='s-hi' />
      <g className='s-2'>
        {[11.6, 15, 18.4, 21.8, 25.2, 28.6, 32].map((x) => (
          <rect key={x} x={x} y='34.6' width='2' height='2.2' />
        ))}
      </g>
      <path className='s-0' d='M5 38.6 H40 V43.4 H9 Q6.4 42 5 38.6 Z' />
      <path className='s-line-gold' strokeWidth='0.5' d='M7.4 40.2 H39.4' />
      <circle cx='44' cy='39' r='5.4' className='s-1' />
      <path className='s-line-hi' strokeWidth='0.45' d='M44 33.6 V44.4 M38.6 39 H49.4 M40.2 35.2 L47.8 42.8 M47.8 35.2 L40.2 42.8' />
      <path className='s-0' d='M37.8 39 A6.2 6.2 0 0 1 50.2 39 Z' />
      <path className='s-line-gold' strokeWidth='0.45' d='M38.8 38.2 A5.2 5.2 0 0 1 49.2 38.2' />
      <path className='s-2' fillOpacity='0.45' d='M8 44 H44 L41 47 H11 Z' />
    </>
  );
}

// The street up the hill: its top, the houses' feet, and the rails the tram's wheels sit on
const streetY = (x) => 55.6 - 0.225 * x;
const HOUSES = [
  { top: 30, tone: 's-2', lit: true },
  { top: 27, tone: 's-5', lit: false },
  { top: 24, tone: 's-1', lit: true },
  { top: 21, tone: 's-hi', lit: false },
  { top: 18, tone: 's-2', lit: true },
];

export function Tram({ id }) {
  return (
    <>
      <Sky id={id} top='3' bottom='5' />
      <circle cx='9' cy='9' r='3.4' className='s-hi' />
      <Cloud x={34} y={10} s={0.7} tone='s-5' />
      {HOUSES.map((house, i) => {
        const x = i * 10.4;
        return (
          <g key={x}>
            <rect x={x} y={house.top} width='10.4' height={60 - house.top} className={house.tone} />
            <path className='s-0' d={`M${x - 0.4} ${house.top} L${x + 5.2} ${house.top - 4} L${x + 10.8} ${house.top} Z`} />
            <g className={house.lit ? 's-gold' : 's-2'}>
              <rect x={x + 2} y={house.top + 3} width='2.2' height='2.6' />
              <rect x={x + 6.2} y={house.top + 3} width='2.2' height='2.6' />
              <rect x={x + 2} y={house.top + 8.4} width='2.2' height='2.6' />
              <rect x={x + 6.2} y={house.top + 8.4} width='2.2' height='2.6' />
            </g>
          </g>
        );
      })}
      <path className='s-line-0' strokeWidth='0.35' d='M0 35.6 L52 23.9' />
      <path className='s-0' d={`M0 ${streetY(0)} L52 ${streetY(52)} V60 H0 Z`} />
      <path className='s-line-hi' strokeWidth='0.45' strokeOpacity='0.8' d='M0 56.4 L52 44.7' />
      <g transform='rotate(-13 24 50)'>
        <path className='s-line-0' strokeWidth='0.45' d='M24 38.6 L26 30.5' />
        <rect x='13' y='38.6' width='22' height='1.6' className='s-0' />
        <rect x='12' y='40' width='24' height='9' rx='1.6' className='s-gold' />
        <rect x='12' y='40' width='24' height='2.4' className='s-hi' />
        <g className='s-2'>
          {[14, 18, 22, 26, 30].map((x) => (
            <rect key={x} x={x} y='43' width='2.8' height='3' />
          ))}
        </g>
        <circle cx='34.6' cy='47' r='0.6' className='s-hi' />
        <circle cx='16' cy='49.6' r='1.4' className='s-0' />
        <circle cx='32' cy='49.6' r='1.4' className='s-0' />
      </g>
    </>
  );
}

export function CamperVan({ id }) {
  return (
    <>
      <Sky id={id} top='3' bottom='5' />
      <circle cx='39' cy='29' r='6' className='s-gold' />
      <rect y='30.4' width='52' height='9' className='s-2' />
      <path className='s-gold' fillOpacity='0.7' d='M34 32 H44 V32.7 H34 Z M35.6 34 H42.4 V34.6 H35.6 Z' />
      <path className='s-1' d='M0 28 Q8 24 14 27 L16 31 H0 Z' />
      <path className='s-1' d='M0 40 Q20 35.6 52 38.4 V60 H0 Z' />
      <path className='s-0' d='M0 48 Q26 45 52 47 V54 Q26 51 0 58 Z' />
      <path className='s-line-hi' strokeWidth='0.45' strokeDasharray='2.4 2' d='M0 52.8 Q26 48.6 52 50.6' />
      <path className='s-gold-dark' d='M14 32.6 Q24 31 34 32.6 Q24 33.6 14 32.6 Z' />
      <path className='s-hi' d='M12 44 V35.8 Q12 33.4 14.4 33.4 H32.6 Q36 33.4 37.4 36.8 L38.6 40.2 V44 Z' />
      <path className='s-gold' d='M12 39.8 H38.5 V44 H12 Z' />
      <g className='s-2'>
        <rect x='14' y='35' width='4' height='3.4' />
        <rect x='19.4' y='35' width='4' height='3.4' />
        <rect x='24.8' y='35' width='4' height='3.4' />
        <path d='M30.4 35 H33.2 Q35 35 35.9 37.8 V38.4 H30.4 Z' />
      </g>
      <rect x='37' y='40.6' width='1.6' height='1' className='s-hi' />
      <rect x='11' y='43.2' width='28.6' height='1.2' className='s-0' />
      <circle cx='17' cy='44.4' r='2.6' className='s-0' />
      <circle cx='33' cy='44.4' r='2.6' className='s-0' />
      <circle cx='17' cy='44.4' r='0.9' className='s-hi' />
      <circle cx='33' cy='44.4' r='0.9' className='s-hi' />
    </>
  );
}

export function Gondola({ id }) {
  return (
    <>
      <Sky id={id} top='2' bottom='5' />
      <circle cx='30' cy='9' r='3' className='s-hi' />
      <path className='s-1' d='M0 4 H13.4 V44 H0 Z' />
      <path className='s-2' d='M38.6 12 L45.3 7.6 L52 12 V44 H38.6 Z' />
      <g className='s-gold'>
        {[12, 20, 28, 36].map((y) => (
          <path key={y} d={`M2.4 ${y + 3.6} V${y + 1.3} a1.3 1.3 0 0 1 2.6 0 V${y + 3.6} Z M7.8 ${y + 3.6} V${y + 1.3} a1.3 1.3 0 0 1 2.6 0 V${y + 3.6} Z`} />
        ))}
      </g>
      <g className='s-4'>
        {[16, 24, 32].map((y) => (
          <path key={y} d={`M41 ${y + 3.6} V${y + 1.3} a1.3 1.3 0 0 1 2.6 0 V${y + 3.6} Z M46.8 ${y + 3.6} V${y + 1.3} a1.3 1.3 0 0 1 2.6 0 V${y + 3.6} Z`} />
        ))}
      </g>
      <path className='s-0' d='M12 28 Q26 20 40 28 V31.6 H36.4 Q26 25 15.6 31.6 H12 Z' />
      <path className='s-line-hi' strokeWidth='0.4' strokeOpacity='0.7' d='M12 27.4 Q26 19.4 40 27.4' />
      <rect y='40' width='52' height='20' className='s-4' />
      <rect y='40' width='13.4' height='9' className='s-1' fillOpacity='0.35' />
      <rect x='38.6' y='40' width='13.4' height='8' className='s-2' fillOpacity='0.35' />
      <path className='s-line-hi' strokeWidth='0.45' strokeOpacity='0.75' d='M18 42 H26 M30 43.4 H36 M4 55 H14 M34 56.4 H46' />
      <path className='s-0' d='M6 47.6 Q24 52.6 44 44.6 Q45.6 43.4 46.6 41 Q47.2 43.8 45 45.8 Q26 55 7.6 49.2 Z' />
      <path className='s-gold-dark' d='M45.2 41.8 L47.8 40.2 V42.4 Z' />
      <rect x='24' y='46.4' width='6' height='2.2' className='s-1' />
      <circle cx='12' cy='36.2' r='1.2' className='s-0' />
      <ellipse cx='12' cy='35.2' rx='1.9' ry='0.5' className='s-gold-dark' />
      <path className='s-hi' d='M10.8 37.8 H13.2 L13.8 43.8 H10.2 Z' />
      <path className='s-line-0' strokeWidth='0.35' d='M10.5 39.4 H13.5 M10.4 41 H13.6 M10.3 42.6 H13.7' />
      <path className='s-0' d='M10.4 43.8 H13.6 L13.3 48.6 H10.7 Z' />
      <path className='s-line-0' strokeWidth='0.6' d='M13.6 39.2 L19.4 53' />
    </>
  );
}

/** A husky running right, its feet on (x, y). */
function Dog({ x, y, s = 1 }) {
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <path className='s-0' d='M-3 -2.6 Q-1 -3.6 1.6 -3 L3 -4.4 L4.6 -4 L5.2 -3 L3.6 -2.2 Q2.6 -1.2 1 -1.6 H-2 Q-3 -1.8 -3 -2.6 Z' />
      <path className='s-0' d='M3.3 -4.2 L3.8 -5.6 L4.4 -4.1 Z' />
      <path className='s-line-0' strokeWidth='0.55' d='M-2.2 -1.8 L-3.6 0 M-1.4 -1.8 L-0.6 0 M0.8 -1.8 L-0.2 0 M1.8 -1.8 L3.2 -0.2 M-2.9 -2.6 Q-4.4 -3.4 -4.4 -4.6' />
    </g>
  );
}

export function DogSled({ id }) {
  return (
    <>
      <Sky id={id} top='1' bottom='3' />
      <path className='s-hi' d={sparkles([[8, 8, 0.8], [20, 13, 0.6], [30, 6, 0.7], [47, 18, 0.6], [4, 22, 0.5]])} />
      <circle cx='40' cy='10' r='3.2' className='s-hi' />
      <circle cx='41.4' cy='9' r='3' className='s-1' />
      <path className='s-2' d='M0 36 L10 24 L17 31 L26 20 L36 32 L44 26 L52 33 V40 H0 Z' />
      <path className='s-5' d='M10 24 L12.8 27.4 L10.8 26.6 L8.6 27.6 Z M26 20 L29.2 23.8 L26.8 23 L24.4 24.4 Z M44 26 L46.4 28.6 L44.4 28 L42.4 28.8 Z' />
      <path className='s-hi' d='M0 38 Q26 34 52 38 V60 H0 Z' />
      <path className='s-1' d={`${tree(5, 38.4, 4)} ${tree(9, 37.6, 3)} ${tree(46, 37.4, 3.6)}`} />
      <path className='s-5' fillOpacity='0.7' d='M0 51 Q16 47 30 51 T52 49 V60 H0 Z' />
      <path className='s-line-0' strokeWidth='0.3' strokeOpacity='0.4' d='M0 50.2 Q10 48.6 20 47.6' />
      <path className='s-line-0' strokeWidth='0.35' d='M17.4 44 L45 41.6' />
      <Dog x={23} y={46.4} s={0.9} />
      <Dog x={30.4} y={45.6} s={0.9} />
      <Dog x={37.8} y={44.8} s={0.88} />
      <Dog x={45} y={44} s={0.86} />
      <path className='s-1' d='M7 41.6 H16 L17 45.6 H7.4 Z' />
      <path className='s-line-0' strokeWidth='0.55' d='M4.6 47.4 H18 Q20 47.4 20.4 45.8 M7.6 45.6 V47.4 M15.6 45.6 V47.4 M7.4 45.6 L6.6 38.6' />
      <circle cx='5.6' cy='34.8' r='1.4' className='s-0' />
      <path className='s-0' d='M4.2 36.2 H7 L7.6 42 H4 Z M4.4 42 H7.2 L7 46.8 H4.8 Z' />
      <path className='s-line-0' strokeWidth='0.5' d='M7 37.6 L8 39.6' />
    </>
  );
}

export function Rocket({ id }) {
  return (
    <>
      <Sky id={id} top='1' bottom='3' />
      <path className='s-hi' d={sparkles([[14, 26, 0.8], [38, 24, 0.9], [11, 40, 0.6], [20, 16, 0.5], [34, 14, 0.5], [42, 33, 0.5]])} />
      <circle cx='37' cy='41' r='4.2' className='s-hi' />
      <circle cx='35.8' cy='40' r='0.9' className='s-5' />
      <circle cx='38.4' cy='42.6' r='0.6' className='s-5' />
      <path className='s-2' d='M-4 62 Q26 46 56 62 Z' />
      <path className='s-line-hi' strokeWidth='0.5' strokeOpacity='0.6' d='M-2 59.6 Q26 45 54 59.6' />
      <g className='s-5'>
        <circle cx='22' cy='50' r='2.6' />
        <circle cx='26' cy='51.4' r='3' />
        <circle cx='30' cy='50' r='2.6' />
        <circle cx='19' cy='52.6' r='2' fillOpacity='0.7' />
        <circle cx='33' cy='52.6' r='2' fillOpacity='0.7' />
      </g>
      <path className='s-gold' d='M23.4 41 Q26 51 26 51 Q26 51 28.6 41 Z' />
      <path className='s-hi' d='M24.8 41 Q26 46.4 26 46.4 Q26 46.4 27.2 41 Z' />
      <path className='s-gold-dark' d='M21.4 32 L17.4 40.6 V42 L21.4 40 Z M30.6 32 L34.6 40.6 V42 L30.6 40 Z' />
      <path className='s-hi' d='M26 11 Q30.6 16 30.6 25 V40 H21.4 V25 Q21.4 16 26 11 Z' />
      <path className='s-5' d='M26 11 Q30.6 16 30.6 25 V40 H27.4 V25 Q27.4 17 26 11 Z' />
      <path className='s-gold-dark' d='M23.2 15.4 H28.8 Q29.6 16.6 30 18 H22 Q22.4 16.6 23.2 15.4 Z' />
      <rect x='21.4' y='34' width='9.2' height='1.4' className='s-gold-dark' />
      <circle cx='26' cy='25.4' r='2.4' className='s-gold' />
      <circle cx='26' cy='25.4' r='1.6' className='s-2' />
      <circle cx='25.4' cy='24.8' r='0.45' className='s-hi' />
      <rect x='25.4' y='35.6' width='1.2' height='6' className='s-0' />
      <path className='s-0' d='M23 40 H29 L28.4 41.4 H23.6 Z' />
    </>
  );
}

export function Regatta({ id }) {
  return (
    <>
      <Sky id={id} top='3' bottom='5' />
      <path className='s-line-0' strokeWidth='0.4' d={gull(31, 22, 0.55)} />
      <path className='s-2' d={waves(40.6, 0.8, 8)} />
      <path className='s-1' d={waves(46, 1, 10)} />
      <path className='s-line-0' strokeWidth='0.4' d='M14 29.4 V40' />
      <path className='s-5' d='M14.4 30 L19.4 40 H14.4 Z' />
      <path className='s-4' d='M13.6 31.6 V40 H10.4 Z' />
      <path className='s-1' d='M9.6 40.4 H20.4 L19.4 41.8 H11 Z' />
      <path className='s-line-0' strokeWidth='0.6' d='M26 13 V41' />
      <path className='s-hi' d='M26.6 13.6 Q31 25 36.4 40 H26.6 Z' />
      <path className='s-5' d='M25.4 16.6 V40 H16.6 Q21 30 25.4 16.6 Z' />
      <path className='s-line-0' strokeWidth='0.3' strokeOpacity='0.5' d='M27 21 Q29.4 22 30.6 21.4 M27 28 Q31 29.4 33.2 28.6' />
      <path className='s-line-0' strokeWidth='0.5' d='M26.4 40 H36.6' />
      <path className='s-0' d='M15 41 H39 L36.4 44.8 H18 Q16 43.4 15 41 Z' />
      <path className='s-line-gold' strokeWidth='0.5' d='M17 42.4 H37.6' />
      <path className='s-gold' d='M26 13 L29.4 13.8 L26 14.8 Z' />
      <path className='s-line-hi' strokeWidth='0.5' d='M38.6 44.4 q1.6 -1 3 0 M12.4 45 q1.4 -1 2.8 0' />
    </>
  );
}

export function Pigeon({ id }) {
  return (
    <>
      <Sky id={id} top='2' bottom='4' />
      <Cloud x={36} y={13} s={0.7} tone='s-5' />
      <Cloud x={3} y={43} s={0.9} tone='s-5' />
      <path className='s-0' d='M0 60 V50 L5 46 L10 50 V48 H14 V44 L19 40 L24 44 V60 Z M24 60 V47 H32 V43 L37 39.6 L42 43 V46 H52 V60 Z' />
      <path className='s-0' d='M7 47.6 V44 H8.6 V46 Z M44 46 V42 H45.8 V46 Z' />
      <g className='s-gold'>
        <rect x='16.6' y='46' width='1.6' height='2' />
        <rect x='20' y='46' width='1.6' height='2' />
        <rect x='35.4' y='45' width='1.6' height='2' />
      </g>
      <path className='s-5' d='M14 31.6 L6.4 33.4 L7.4 31 L6.4 28.6 Z' />
      <path className='s-5' d='M20 28.6 Q17 18 9.6 13.4 Q16.6 15 23.4 27.4 Z' />
      <ellipse cx='21' cy='30.4' rx='8' ry='3.6' transform='rotate(-8 21 30.4)' className='s-hi' />
      <circle cx='30' cy='27.4' r='2.5' className='s-hi' />
      <path className='s-4' d='M27.2 28.2 Q28.6 31 31 29.8 Q29.6 29.6 28.8 27.8 Z' />
      <path className='s-hi' d='M22 28 Q22.6 16 18.4 8.6 Q27 14.6 27.6 27.4 Z' />
      <path className='s-line-0' strokeWidth='0.3' strokeOpacity='0.45' d='M21.6 23 Q22.6 18 20.6 12.6 M24 25 Q25.4 19 23.4 13.4' />
      <path className='s-gold-dark' d='M32.3 26.8 L34.6 27.6 L32.4 28.4 Z' />
      <circle cx='30.6' cy='26.8' r='0.45' className='s-0' />
      <g transform='rotate(12 37 30.4)'>
        <rect x='33.4' y='28' width='7' height='4.6' className='s-gold' />
        <path className='s-line-0' strokeWidth='0.35' d='M33.4 28 L36.9 30.8 L40.4 28' />
      </g>
    </>
  );
}
