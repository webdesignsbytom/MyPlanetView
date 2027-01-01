import React from 'react';
import { Cloud, Sky } from './ScenePieces';
import { gull, point, sparkles, tree } from './sceneShapes';

// Postage stamp scenes of places (art/StampScene.jsx; 25 Dec 2026, the user: "do all of them"): a
// windmill over tulips, rice terraces, paper lanterns, fireworks over a skyline, a castle on a
// hill, a bridge in fog, a harbour's tall houses, a vineyard, an iceberg, an observatory.

const n = (value) => Math.round(value * 100) / 100;

/** Rows running from the bottom edge to a far point (vx, vy): each a strip, `tones` in turn. */
function Rows({ vx, vy, from, step, count, tones }) {
  return Array.from({ length: count }, (_, i) => {
    const a = from + i * step;
    return <path key={a} className={tones[i % tones.length]} d={`M${vx} ${vy} L${a} 60 H${a + step} Z`} />;
  });
}

const TULIPS = ['s-gold', 's-1', 's-hi', 's-1', 's-gold-dark', 's-1', 's-5', 's-1'];

export function Windmill({ id }) {
  return (
    <>
      <Sky id={id} top='3' bottom='5' />
      <Cloud x={6} y={13} s={0.8} tone='s-hi' />
      <Cloud x={22} y={21} s={0.5} tone='s-5' />
      <rect y='35' width='52' height='25' className='s-2' />
      <path className='s-1' d={`${tree(3, 36, 3)} ${tree(7, 35.6, 2.6)} ${tree(26, 35.8, 2.4)}`} />
      <Rows vx={22} vy={36} from={-44} step={8} count={14} tones={TULIPS} />
      <path className='s-0' d='M35 38 L37.4 21.6 H43.4 L45.8 38 Z' />
      <path className='s-1' d='M36.8 22.2 Q40.4 17.6 44 22.2 Z' />
      <path className='s-gold' d='M39.4 38 V34.4 a1 1 0 0 1 2 0 V38 Z M39.8 27 h1.2 v1.6 h-1.2 Z' />
      {[20, 110, 200, 290].map((angle) => (
        <g key={angle} transform={`rotate(${angle} 40.4 21)`}>
          <rect x='39.8' y='7.6' width='1.2' height='13.4' className='s-0' />
          <rect x='41' y='8.6' width='3.2' height='10.4' className='s-hi' />
          <path className='s-line-0' strokeWidth='0.3' d='M41 11.2 H44.2 M41 13.8 H44.2 M41 16.4 H44.2 M42.6 8.6 V19' />
        </g>
      ))}
      <circle cx='40.4' cy='21' r='0.9' className='s-gold' />
    </>
  );
}

// A terrace's top edge across the hill, `y` down
const terraceEdge = (y) => `M-2 ${n(y)} C12 ${n(y - 2.6)} 22 ${n(y + 1.8)} 32 ${n(y - 0.8)} S48 ${n(y - 2.4)} 54 ${n(y)} V60 H-2 Z`;

export function Terraces({ id }) {
  return (
    <>
      <Sky id={id} top='4' bottom='5' />
      <circle cx='36' cy='20' r='5' className='s-hi' />
      <path className='s-2' fillOpacity='0.7' d='M0 26 Q14 18 30 23 T52 20 V30 H0 Z' />
      <rect y='24' width='52' height='4' className='s-hi' fillOpacity='0.35' />
      {Array.from({ length: 8 }, (_, i) => {
        const y = 28 + i * 3.3;
        return (
          <g key={y}>
            <path className='s-1' d={terraceEdge(y)} />
            <path className={i % 2 ? 's-4' : 's-5'} d={terraceEdge(y + 0.9)} />
          </g>
        );
      })}
      <path className='s-line-hi' strokeWidth='0.35' strokeOpacity='0.6' d='M6 33 H12 M30 38.6 H38 M10 45 H17 M34 48.6 H42' />
      <rect x='41' y='29.6' width='5.4' height='3.4' className='s-2' />
      <path className='s-0' d='M40 30 L43.7 26.8 L47.4 30 Z' />
      <path className='s-0' d='M16.4 41 L18.4 39.4 L20.4 41 Z M17.8 41 H19 V43.4 H17.8 Z' />
      <path className='s-line-0' strokeWidth='0.35' d='M14 45 l0.4 -1.4 l0.4 1.4 M22 44.6 l0.4 -1.4 l0.4 1.4 M26 47.6 l0.4 -1.4 l0.4 1.4' />
    </>
  );
}

/** A paper lantern hanging from (x, y), `s` its size. */
function Lantern({ x, y, s = 1 }) {
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <circle cy='3.4' r='4.4' className='s-gold' fillOpacity='0.2' />
      <rect x='-1' y='0' width='2' height='0.7' className='s-0' />
      <ellipse cy='3.4' rx='2.4' ry='2.8' className='s-gold' />
      <ellipse cy='3.4' rx='1.1' ry='2.8' fill='none' className='s-line-0' strokeWidth='0.25' strokeOpacity='0.45' />
      <rect x='-1' y='6.1' width='2' height='0.7' className='s-0' />
      <path className='s-line-gold' strokeWidth='0.35' d='M0 6.8 V8.4' />
    </g>
  );
}

export function Lanterns({ id }) {
  return (
    <>
      <Sky id={id} top='1' bottom='3' />
      <path className='s-hi' d={sparkles([[26, 8, 0.6], [32, 12, 0.4]])} />
      <path className='s-1' d='M0 8 L6 4 L13 8 V60 H0 Z' />
      <path className='s-1' d='M39 14 H52 V60 H39 Z' />
      <g className='s-gold' fillOpacity='0.85'>
        <rect x='2.6' y='14' width='2.4' height='3' />
        <rect x='8' y='22' width='2.4' height='3' />
        <rect x='2.6' y='32' width='2.4' height='3' />
        <rect x='42' y='20' width='2.4' height='3' />
        <rect x='47' y='30' width='2.4' height='3' />
        <rect x='42' y='40' width='2.4' height='3' />
      </g>
      <path className='s-line-hi' strokeWidth='0.3' strokeOpacity='0.6' d='M0 18 Q26 30 52 16 M0 30 Q26 40 52 28 M6 40 Q26 48 46 40' />
      {[
        [10.4, 21.8, 0.9],
        [20.8, 23.4, 1],
        [31.2, 23, 1],
        [41.6, 20.6, 0.9],
        [13, 33.6, 0.8],
        [26, 34.5, 0.85],
        [39, 32.6, 0.8],
        [19, 42.8, 0.65],
        [33, 42.8, 0.65],
      ].map(([x, y, s]) => (
        <Lantern key={`${x}:${y}`} x={x} y={y} s={s} />
      ))}
      <rect y='52' width='52' height='8' className='s-0' />
      <path className='s-gold' fillOpacity='0.3' d='M18 54 H22 V54.6 H18 Z M30 55.4 H35 V56 H30 Z' />
    </>
  );
}

/** A firework's burst at (x, y), `r` across: rays from its middle, a spark at each end. */
function Burst({ x, y, r, line, dot, count = 16 }) {
  const step = 360 / count;
  const ends = Array.from({ length: count }, (_, i) => point(x, y, r, i * step + step / 4));
  const d = ends.map((end, i) => `M${point(x, y, r * 0.28, i * step + step / 4)} L${end}`).join(' ');
  return (
    <g>
      <path className={line} strokeWidth='0.45' d={d} />
      <g className={dot}>
        {ends.map((end) => {
          const [cx, cy] = end.split(' ');
          return <circle key={end} cx={cx} cy={cy} r='0.55' />;
        })}
      </g>
    </g>
  );
}

export function Fireworks({ id }) {
  return (
    <>
      <Sky id={id} top='1' bottom='3' />
      <Burst x={15} y={20} r={8} line='s-line-gold' dot='s-gold' />
      <Burst x={37} y={16} r={7} line='s-line-hi' dot='s-hi' count={14} />
      <Burst x={28} y={30} r={4.6} line='s-line-gold' dot='s-hi' count={12} />
      <path className='s-line-hi' strokeWidth='0.35' strokeOpacity='0.5' d='M15 40 Q14.6 32 15 28.6 M37 38 Q37.4 28 37 23.6' />
      <path className='s-hi' d={sparkles([[6, 10, 0.5], [46, 28, 0.6], [24, 12, 0.4]])} />
      <path className='s-0' d='M0 50 V40 H4 V36 H8 V41 H11 V32 H14 V30 H16 V32 H18 V42 H22 V38 H26 V34 L28 31 L30 34 V40 H33 V35 H37 V43 H40 V37 H44 V33 H47 V39 H52 V50 Z' />
      <g className='s-gold'>
        {[
          [5, 38],
          [12, 34],
          [15.6, 36],
          [12, 40],
          [27.4, 36.4],
          [34, 37.6],
          [41, 39.4],
          [45, 35.6],
          [48.4, 41],
        ].map(([x, y]) => (
          <rect key={`${x}:${y}`} x={x} y={y} width='0.9' height='1.2' />
        ))}
      </g>
      <rect y='50' width='52' height='10' className='s-1' />
      <path className='s-gold' fillOpacity='0.4' d='M12 52 H18 V52.5 H12 Z M34 53 H40 V53.5 H34 Z M14 55 H17 V55.4 H14 Z' />
    </>
  );
}

export function Castle({ id }) {
  return (
    <>
      <Sky id={id} top='3' bottom='5' />
      <Cloud x={5} y={12} s={0.8} tone='s-hi' />
      <Cloud x={38} y={9} s={0.6} tone='s-5' />
      <path className='s-2' d='M-2 60 V44 Q10 34 26 33 Q42 34 54 44 V60 Z' />
      <path className='s-1' d={`${tree(8, 44, 4)} ${tree(12, 42.6, 3.4)} ${tree(42, 42, 3.8)} ${tree(46, 43.6, 4)}`} />
      <path className='s-line-hi' strokeWidth='0.6' strokeOpacity='0.7' d='M26 34 Q20 40 28 44 Q36 48 30 56 Q28 59 30 62' />
      <path className='s-1' d='M-2 60 V52 Q14 46 30 50 Q42 53 54 49 V60 Z' />
      <rect x='15' y='25' width='22' height='9' className='s-5' />
      <g className='s-5'>
        {[15, 17.4, 19.8, 32.2, 34.6].map((x) => (
          <rect key={x} x={x} y='23.6' width='1.4' height='1.4' />
        ))}
      </g>
      <rect x='22.6' y='13' width='6.8' height='21' className='s-hi' />
      <rect x='13' y='18' width='4.6' height='16' className='s-hi' />
      <rect x='34.4' y='18' width='4.6' height='16' className='s-hi' />
      <path className='s-0' d='M12.4 18 L15.3 10.6 L18.2 18 Z M33.8 18 L36.7 10.6 L39.6 18 Z M22 13 L26 6.6 L30 13 Z' />
      <path className='s-line-0' strokeWidth='0.35' d='M26 6.6 V3.4 M15.3 10.6 V8.4 M36.7 10.6 V8.4' />
      <path className='s-gold' d='M26 3.4 L29.4 4.4 L26 5.4 Z M15.3 8.4 L17.6 9 L15.3 9.6 Z M36.7 8.4 L39 9 L36.7 9.6 Z' />
      <g className='s-1'>
        <path d='M25.2 19 V17.4 a0.8 0.8 0 0 1 1.6 0 V19 Z' />
        <path d='M14.5 23 V21.4 a0.8 0.8 0 0 1 1.6 0 V23 Z' />
        <path d='M35.9 23 V21.4 a0.8 0.8 0 0 1 1.6 0 V23 Z' />
        <rect x='19' y='28' width='1.2' height='1.8' />
        <rect x='31.8' y='28' width='1.2' height='1.8' />
      </g>
      <path className='s-0' d='M24.4 34 V30.4 a1.6 1.6 0 0 1 3.2 0 V34 Z' />
    </>
  );
}

// The bridge's main cable, from one tower's top to the other's (its curve's middle point at y 30),
// and the hangers down to the deck
const CABLE_SAG = 45.4;
const cableY = (x) => {
  const t = (x - 13.6) / (38.4 - 13.6);
  return (1 - t) * (1 - t) * 14.6 + 2 * t * (1 - t) * CABLE_SAG + t * t * 14.6;
};
const HANGERS = [16, 18.5, 21, 23.5, 26, 28.5, 31, 33.5, 36].map((x) => `M${x} ${n(cableY(x))} V33.6`).join(' ');

export function Bridge({ id }) {
  return (
    <>
      <Sky id={id} top='3' bottom='5' />
      <path className='s-4' fillOpacity='0.6' d='M0 32 Q12 26 24 30 T52 28 V36 H0 Z' />
      <path className='s-1' d='M12.2 14 H13.4 V46 H12.2 Z M14.8 14 H16 V46 H14.8 Z M36 14 H37.2 V46 H36 Z M38.6 14 H39.8 V46 H38.6 Z' />
      <path className='s-1' d='M12.2 14.6 H16 V15.6 H12.2 Z M12.2 22 H16 V23 H12.2 Z M12.2 29.6 H16 V30.6 H12.2 Z M36 14.6 H39.8 V15.6 H36 Z M36 22 H39.8 V23 H36 Z M36 29.6 H39.8 V30.6 H36 Z' />
      <path className='s-line-0' strokeWidth='0.5' d='M-2 30 Q6 22 13.6 14.6 Q26 45.4 38.4 14.6 Q46 22 54 30' />
      <path className='s-line-0' strokeWidth='0.22' d={HANGERS} />
      <rect x='-2' y='33.6' width='56' height='2' className='s-0' />
      <path className='s-line-hi' strokeWidth='0.3' strokeOpacity='0.7' d='M-2 33.2 H54' />
      <rect y='36' width='52' height='24' className='s-4' />
      <path className='s-line-hi' strokeWidth='0.45' strokeOpacity='0.7' d='M4 44 H12 M22 47 H30 M38 45 H48' />
      <path className='s-0' d='M30 41.6 H37 L36 43 H31 Z M33 41.6 V39 L35 41.6 Z' />
      <path className='s-hi' fillOpacity='0.55' d='M-2 38 Q14 34 28 37 T54 36 V42 Q40 44 26 41 T-2 42 Z' />
      <path className='s-hi' fillOpacity='0.35' d='M-2 25 Q20 21 36 25 T54 23 V27 Q36 30 20 26.6 T-2 28.6 Z' />
    </>
  );
}

const HOUSE_ROW = [
  { w: 8.6, top: 16, tone: 's-5' },
  { w: 8.4, top: 12, tone: 's-hi' },
  { w: 8.8, top: 18, tone: 's-gold' },
  { w: 8.4, top: 14, tone: 's-4' },
  { w: 8.6, top: 10, tone: 's-hi' },
  { w: 9.2, top: 17, tone: 's-5' },
];

export function Harbour({ id }) {
  let x = 0;
  const houses = HOUSE_ROW.map((house) => {
    const at = { ...house, x };
    x += house.w;
    return at;
  });
  return (
    <>
      <Sky id={id} top='3' bottom='5' />
      <path className='s-line-0' strokeWidth='0.4' d={`${gull(20, 5, 0.6)} ${gull(30, 7, 0.45)}`} />
      {houses.map((house) => (
        <g key={house.x}>
          <path className={house.tone} d={`M${house.x} 38 V${house.top} L${n(house.x + house.w / 2)} ${house.top - 4} L${n(house.x + house.w)} ${house.top} V38 Z`} />
          <g className={house.tone === 's-hi' || house.tone === 's-gold' ? 's-1' : 's-0'}>
            {[house.top + 3, house.top + 8.4, house.top + 13.8].filter((y) => y < 32).map((y) => (
              <g key={y}>
                <rect x={n(house.x + 1.6)} y={y} width='1.8' height='2.8' />
                <rect x={n(house.x + house.w - 3.4)} y={y} width='1.8' height='2.8' />
              </g>
            ))}
            <rect x={n(house.x + house.w / 2 - 1)} y='34' width='2' height='4' />
          </g>
        </g>
      ))}
      <rect y='38' width='52' height='3.4' className='s-0' />
      <rect y='41.4' width='52' height='18.6' className='s-2' />
      {houses.map((house) => (
        <rect key={house.x} x={house.x} y='41.4' width={house.w} height='6.6' className={house.tone} fillOpacity='0.28' />
      ))}
      <path className='s-line-hi' strokeWidth='0.45' strokeOpacity='0.75' d='M3 51 H11 M20 54 H28 M38 52 H47' />
      <path className='s-line-0' strokeWidth='0.4' d='M12 46 V39.4 M38 48.4 V41' />
      <path className='s-hi' d='M12.4 39.8 L16 45 H12.4 Z M38.4 41.4 L42 47 H38.4 Z' />
      <path className='s-0' d='M7.6 46 H17 L15.6 48 H9 Z M33.6 48.4 H43 L41.6 50.4 H35 Z' />
    </>
  );
}

const VINES = ['s-0', 's-2'];

export function Vineyard({ id }) {
  return (
    <>
      <Sky id={id} top='2' bottom='5' />
      <circle cx='16' cy='30' r='6' className='s-gold' />
      <path className='s-2' d='M0 30 Q12 24 26 28 T52 25 V36 H0 Z' />
      <rect x='33' y='22.6' width='7' height='4.2' className='s-hi' />
      <path className='s-0' d='M32.4 22.8 L36.5 20.2 L40.6 22.8 Z' />
      <rect x='35.8' y='24.4' width='1.4' height='2.4' className='s-1' />
      <path className='s-0' d='M31 27 Q29.8 22 31 17.4 Q32.2 22 31 27 Z M42.6 26.6 Q41.4 21.6 42.6 17 Q43.8 21.6 42.6 26.6 Z M45 26.4 Q44 22.6 45 19 Q46 22.6 45 26.4 Z' />
      <path className='s-1' d='M0 34 Q20 30 52 35 V60 H0 Z' />
      <Rows vx={30} vy={33} from={-36} step={6} count={20} tones={VINES} />
      <path className='s-gold-dark' d='M2 44 Q6 40 10 42 Q12 38 15 41 Q14 44 11 45 Q12 48 8 48 Q5 48 6 45 Q3 46 2 44 Z' />
      <path className='s-line-0' strokeWidth='0.4' d='M8 44.4 L10.6 41.2' />
      <g className='s-0'>
        {[
          [7, 49],
          [9.4, 49],
          [11.8, 49],
          [8.2, 51.2],
          [10.6, 51.2],
          [9.4, 53.4],
        ].map(([cx, cy]) => (
          <circle key={`${cx}:${cy}`} cx={cx} cy={cy} r='1.3' />
        ))}
      </g>
      <g className='s-5'>
        <circle cx='6.6' cy='48.6' r='0.35' />
        <circle cx='9' cy='48.6' r='0.35' />
        <circle cx='7.8' cy='50.8' r='0.35' />
      </g>
    </>
  );
}

export function Iceberg({ id }) {
  return (
    <>
      <Sky id={id} top='4' bottom='5' />
      <circle cx='12' cy='14' r='3.6' className='s-hi' />
      <path className='s-line-0' strokeWidth='0.4' d={`${gull(36, 10, 0.6)} ${gull(42, 13, 0.45)}`} />
      <rect y='38' width='52' height='22' className='s-2' />
      <path className='s-3' fillOpacity='0.65' d='M10 38 L6 46 L12 56 L30 58 L44 50 L42 38 Z' />
      <path className='s-hi' d='M12 38 L16 28 L20 30 L25 14 L30 22 L33 20 L40 38 Z' />
      <path className='s-5' d='M25 14 L27 38 H20 L22.6 24 Z M33 20 L40 38 H35 Z M16 28 L18 38 H12 Z' />
      <path className='s-line-hi' strokeWidth='0.5' d='M8 38.3 H44' />
      <path className='s-hi' d='M44 40.2 L46 38.8 L49 39.2 L50.2 40.4 Z M3 41 L5 40 L7.4 40.6 L7 41.4 Z' />
      <path className='s-line-hi' strokeWidth='0.4' strokeOpacity='0.6' d='M2 47 H8 M44 46 H50 M16 59 H24' />
    </>
  );
}

export function Observatory({ id }) {
  return (
    <>
      <Sky id={id} top='1' bottom='3' />
      <path className='s-4' fillOpacity='0.3' d='M-4 36 Q20 16 56 6 V14 Q24 24 -4 44 Z' />
      <path className='s-hi' d={sparkles([[12, 14, 0.8], [38, 12, 0.7], [20, 22, 0.5], [44, 24, 0.6], [8, 30, 0.5], [30, 8, 0.4]])} />
      <g className='s-hi'>
        <circle cx='16' cy='9' r='0.3' />
        <circle cx='26' cy='16' r='0.3' />
        <circle cx='34' cy='20' r='0.25' />
        <circle cx='42' cy='16' r='0.3' />
        <circle cx='10' cy='22' r='0.25' />
      </g>
      <path className='s-line-hi' strokeWidth='0.4' d='M35 11 L42 7.4' />
      <path className='s-1' d='M-2 60 V46 Q14 40 26 41 Q40 42 54 47 V60 Z' />
      <rect x='18' y='33' width='16' height='8.6' className='s-2' />
      <path className='s-hi' d='M17 33.4 A9 9 0 0 1 35 33.4 Z' />
      <path className='s-0' d='M24.6 33.4 V25.4 Q26 24.6 27.4 25.4 V33.4 Z' />
      <path className='s-gold' d='M25.4 28.4 L31 21.6 L32.4 22.8 L26.8 29.6 Z' />
      <rect x='16.6' y='33' width='18.8' height='1' className='s-1' />
      <path className='s-gold' d='M24.8 41.6 V38.2 a1.2 1.2 0 0 1 2.4 0 V41.6 Z' />
      <rect x='20' y='36' width='1.6' height='1.6' className='s-gold' fillOpacity='0.85' />
      <rect x='30.4' y='36' width='1.6' height='1.6' className='s-gold' fillOpacity='0.85' />
      <path className='s-line-hi' strokeWidth='0.4' strokeOpacity='0.6' d='M26 42 Q22 48 28 52 Q32 55 30 60' />
    </>
  );
}
