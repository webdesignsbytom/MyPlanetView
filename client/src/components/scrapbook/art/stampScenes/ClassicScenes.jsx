import React from 'react';
import { H, W, facetStar, point, rays, sparkles, stripes } from './sceneShapes';

// The postage stamps' classic pictures (art/StampScene.jsx; 25 Dec 2026, the user: "do all 30"):
// a compass rose, a globe, a suitcase of travel labels, a passport of stamps, a post horn, an old
// map to a gold X.

const COMPASS_LONG = facetStar(26, 30, 4, 15, 3.2);
const COMPASS_SHORT = facetStar(26, 30, 4, 10, 2.6, -45);
const COMPASS_TICKS = Array.from({ length: 36 }, (_, i) => `M${point(26, 30, i % 9 === 0 ? 16.4 : 17.4, i * 10)} L${point(26, 30, 19, i * 10)}`).join(' ');

export function Compass() {
  return (
    <>
      <rect width={W} height={H} className='s-3' />
      <path className='s-ray' d={rays(26, 30, 24)} />
      <circle cx='26' cy='30' r='19' fill='none' className='s-line-hi' strokeWidth='0.8' />
      <circle cx='26' cy='30' r='16.8' fill='none' className='s-line-hi' strokeWidth='0.4' />
      <path className='s-line-hi' strokeWidth='0.4' d={COMPASS_TICKS} />
      {COMPASS_SHORT.map((facet, k) => (
        <g key={k}>
          <path className='s-4' d={facet.light} />
          <path className='s-2' d={facet.dark} />
        </g>
      ))}
      {COMPASS_LONG.map((facet, k) => (
        <g key={k}>
          <path className={k === 0 ? 's-gold' : 's-hi'} d={facet.light} />
          <path className={k === 0 ? 's-gold-dark' : 's-5'} d={facet.dark} />
        </g>
      ))}
      <circle cx='26' cy='30' r='2' className='s-0' />
      <circle cx='26' cy='30' r='0.8' className='s-hi' />
      <text x='26' y='9.6' textAnchor='middle' fontSize='4' className='s-hi s-letter'>
        N
      </text>
    </>
  );
}

export function Globe({ id }) {
  return (
    <>
      <rect width={W} height={H} className='s-3' />
      <path className='s-ray' d={rays(26, 27, 18)} />
      <defs>
        <clipPath id={`${id}g`}>
          <circle cx='26' cy='27' r='15' />
        </clipPath>
      </defs>
      <rect x='24.8' y='44.4' width='2.4' height='5' className='s-0' />
      <ellipse cx='26' cy='50.6' rx='8' ry='2' className='s-0' />
      <ellipse cx='26' cy='50' rx='6' ry='0.8' className='s-1' />
      <circle cx='26' cy='27' r='15' className='s-4' />
      <g clipPath={`url(#${id}g)`}>
        <path
          className='s-2'
          d='M14 18 Q18 14 23 16 Q26 20 22 23 Q24 28 20 31 Q16 30 15 25 Q12 22 14 18 Z M28 14 Q33 13 36 16 Q34 19 30 18 Q28 17 28 14 Z M30 24 Q36 22 40 27 Q39 33 34 36 Q31 33 32 29 Q29 27 30 24 Z M17 35 Q21 34 24 37 Q22 40 18 39 Z'
        />
        <g fill='none' className='s-line-hi' strokeWidth='0.35' strokeOpacity='0.7'>
          <ellipse cx='26' cy='27' rx='10' ry='15' />
          <ellipse cx='26' cy='27' rx='5' ry='15' />
          <path d='M26 12 V42 M11 27 H41 M12.73 20 H39.27 M12.73 34 H39.27 M17 15 H35 M17 39 H35' />
        </g>
        <ellipse cx='20' cy='19' rx='4' ry='2.4' className='s-hi' fillOpacity='0.35' transform='rotate(-35 20 19)' />
      </g>
      <circle cx='26' cy='27' r='15' fill='none' className='s-line-0' strokeWidth='0.5' />
      <path className='s-line-gold' strokeWidth='1.4' d='M22.94 9.67 A17.6 17.6 0 0 1 29.06 44.33' />
    </>
  );
}

export function Suitcase() {
  return (
    <>
      <rect width={W} height={H} className='s-3' />
      <path className='s-2' fillOpacity='0.35' d={stripes(3, 3)} />
      <rect y='48' width={W} height='12' className='s-2' />
      <rect y='47.6' width={W} height='0.6' className='s-4' />
      <ellipse cx='26' cy='48.6' rx='19' ry='1.6' className='s-0' fillOpacity='0.45' />
      <path className='s-line-0' strokeWidth='1.6' d='M21 24 V20.4 Q21 18.6 22.8 18.6 H29.2 Q31 18.6 31 20.4 V24' />
      <rect x='7' y='24' width='38' height='24' rx='3' className='s-1' />
      <path className='s-line-0' strokeWidth='0.5' d='M7 30 H45' />
      <g className='s-0'>
        <rect x='14' y='24' width='2.6' height='24' />
        <rect x='35.4' y='24' width='2.6' height='24' />
      </g>
      <g className='s-gold'>
        <rect x='13.4' y='28.6' width='3.8' height='2.6' rx='0.5' />
        <rect x='34.8' y='28.6' width='3.8' height='2.6' rx='0.5' />
      </g>
      <circle cx='23' cy='37' r='5' className='s-gold' />
      <circle cx='23' cy='37' r='3.6' fill='none' className='s-line-0' strokeWidth='0.4' />
      <path className='s-0' d={sparkles([[23, 37, 1.8]])} />
      <g transform='rotate(-12 31 41)'>
        <rect x='26.4' y='38' width='9.4' height='6' rx='0.6' className='s-hi' />
        <path className='s-line-0' strokeWidth='0.45' strokeOpacity='0.5' d='M28 40 H34.2 M28 42 H32.4' />
      </g>
      <ellipse cx='41' cy='41.6' rx='2.8' ry='2' className='s-5' transform='rotate(14 41 41.6)' />
      <path className='s-4' d='M9 36.4 L13 38.4 L9 40.4 Z' />
      <rect x='38' y='25.4' width='5.4' height='3.2' className='s-5' transform='rotate(8 40.7 27)' />
    </>
  );
}

export function Passport() {
  return (
    <>
      <rect width={W} height={H} className='s-3' />
      <path className='s-ray' d={rays(26, 35, 18)} />
      <path className='s-0' d='M4.6 18.6 L26 21 L47.4 18.6 V48.6 L26 51 L4.6 48.6 Z' />
      <path className='s-hi' d='M6 19.8 L26 22 V49.6 L6 47.4 Z' />
      <path className='s-5' d='M46 19.8 L26 22 V49.6 L46 47.4 Z' />
      <path className='s-4' fillOpacity='0.6' d='M24.4 21.8 L26 22 V49.6 L24.4 49.4 Z' />
      <circle cx='14.6' cy='30.4' r='4.4' fill='none' className='s-line-0' strokeWidth='0.6' strokeOpacity='0.75' />
      <circle cx='14.6' cy='30.4' r='3.2' fill='none' className='s-line-0' strokeWidth='0.35' strokeOpacity='0.75' />
      <path className='s-0' fillOpacity='0.75' d={sparkles([[14.6, 30.4, 1.6]])} />
      <g transform='rotate(-8 16 41)'>
        <rect x='11' y='38' width='10' height='6' rx='0.6' fill='none' className='s-line-0' strokeWidth='0.6' strokeOpacity='0.75' />
        <path className='s-line-0' strokeWidth='0.35' strokeOpacity='0.75' d='M12.6 40.4 H19.4 M12.6 42 H17.6' />
      </g>
      <ellipse cx='36.4' cy='29.4' rx='5.4' ry='3.4' fill='none' className='s-line-gold' strokeWidth='0.7' />
      <path className='s-line-gold' strokeWidth='0.4' d='M32.6 29.4 H40.2' />
      <path className='s-line-0' strokeWidth='0.6' strokeOpacity='0.75' d='M31 36.6 L39 36.6 L35 43 Z' />
      <rect x='38.6' y='39.6' width='5' height='6' className='s-gold' />
      <rect x='39.4' y='40.4' width='3.4' height='4.4' className='s-gold-dark' />
      <path className='s-line-0' strokeWidth='0.35' strokeOpacity='0.5' d='M29 45 H35 M29 46.6 H33' />
    </>
  );
}

export function PostHorn() {
  return (
    <>
      <rect width={W} height={H} className='s-3' />
      <path className='s-ray' d={rays(26, 30, 20)} />
      <circle cx='26' cy='30' r='18.4' fill='none' className='s-line-hi' strokeWidth='0.5' />
      <circle cx='26' cy='30' r='17' fill='none' className='s-line-hi' strokeWidth='0.3' />
      <path className='s-line-hi' strokeWidth='1' d='M21 23.4 Q17 13 26 11 Q35 13 31 23.4' />
      <path className='s-hi' d='M26 11 L21 8.4 L21.6 13 Z M26 11 L31 8.4 L30.4 13 Z M25.4 11.6 L23 18 L24.4 17.6 L25.6 19 Z M26.6 11.6 L29 18 L27.6 17.6 L26.4 19 Z' />
      <circle cx='26' cy='11' r='1' className='s-hi' />
      <ellipse cx='24' cy='31' rx='9' ry='7' fill='none' className='s-line-gold' strokeWidth='2.6' />
      <path className='s-line-gold' strokeWidth='1.6' d='M15.4 29 L8 27 M24 24 Q30 24 33 28' />
      <circle cx='7.6' cy='26.9' r='1' className='s-gold-dark' />
      <path className='s-gold' d='M32 28 Q36 27 40 22.6 L44 22.6 Q45 30 44 37.4 L40 37.4 Q36 33 32 32 Z' />
      <ellipse cx='44' cy='30' rx='1.4' ry='7.4' className='s-gold-dark' />
      <path className='s-line-hi' strokeWidth='0.5' d='M44.4 23.4 Q45.2 30 44.4 36.6' />
      <path className='s-hi' d={sparkles([[10, 45, 1.2], [42, 47, 1], [12, 16, 0.9], [44, 14, 1]])} />
    </>
  );
}

const TRAIL = 'M14 40 Q18 34 24 33 Q30 32 31 28 Q32 24 35.4 24';
const ISLAND = 'M12 18 Q20 10 32 14 Q42 16 42 26 Q46 34 38 42 Q30 50 20 46 Q10 44 10 34 Q6 26 12 18 Z';

export function TreasureMap() {
  return (
    <>
      <rect width={W} height={H} className='s-5' />
      <path className='s-4' fillOpacity='0.6' fillRule='evenodd' d='M0 0 H52 V60 H0 Z M2.5 2.5 V57.5 H49.5 V2.5 Z' />
      <path
        className='s-line-0'
        strokeWidth='0.4'
        strokeOpacity='0.35'
        d='M14 7 q1.5 -1 3 0 q1.5 1 3 0 M40 8 q1.5 -1 3 0 q1.5 1 3 0 M44 40 q1.5 -1 3 0 q1.5 1 3 0 M4 48 q1.5 -1 3 0 q1.5 1 3 0 M22 54 q1.5 -1 3 0 q1.5 1 3 0'
      />
      <path className='s-4' d={ISLAND} />
      <path className='s-line-0' strokeWidth='0.5' strokeOpacity='0.7' d={ISLAND} />
      <path className='s-2' d='M18 26 L21 21 L24 26 Z M23 25 L26.4 19.6 L29.8 25 Z' />
      <g className='s-2'>
        <circle cx='30' cy='34' r='1.2' />
        <circle cx='33' cy='36' r='1.2' />
        <circle cx='28' cy='38' r='1.2' />
      </g>
      <path className='s-line-0' strokeWidth='0.7' strokeDasharray='1.2 1.2' d={TRAIL} />
      <path className='s-line-gold' strokeWidth='1.6' d='M34 22.6 L37.2 25.8 M37.2 22.6 L34 25.8' />
      <circle cx='44' cy='50' r='4' fill='none' className='s-line-0' strokeWidth='0.4' />
      <path className='s-0' d='M44 46 L45 50 L44 54 L43 50 Z' />
      <path className='s-gold' d='M44 46 L45 50 H43 Z' />
      <path className='s-0' d='M8 52 H16 L14.6 54 H9.4 Z M12 52 V46 L15.4 51 Z' />
      <rect x='1.5' y='1.5' width='10' height='7' rx='1' className='s-1' />
    </>
  );
}
