import React from 'react';
import { Blossom, Cloud, Sky, Sunflower } from './ScenePieces';
import { snowPine } from './sceneShapes';

// The postage stamps' seasons (art/StampScene.jsx; 25 Dec 2026, the user: "do all 30"): snowy
// pines, a blossom branch with a swallow, a sunflower field, an autumn lane.

const PINES = [
  [12, 50, 18],
  [22, 52, 13],
  [31, 46, 8],
  [40, 50, 20],
  [47, 53, 10],
].map(([x, y, h]) => snowPine(x, y, h));

const SNOW = [
  [4, 12], [9, 20], [14, 9], [19, 16], [24, 6], [27, 22], [33, 12], [36, 19], [41, 8], [45, 15],
  [49, 24], [6, 28], [17, 26], [30, 30], [44, 30], [11, 36], [37, 38], [23, 37], [3, 42], [49, 40],
];

export function Winter({ id }) {
  return (
    <>
      <Sky id={id} />
      <path className='s-5' d='M0 38 Q16 32 30 37 Q42 41 52 35 V60 H0 Z' />
      <path className='s-hi' d='M0 48 Q20 42 52 49 V60 H0 Z' />
      {PINES.map((pine, i) => (
        <g key={i}>
          <path className='s-1' d={pine.pine} />
          <path className='s-hi' d={pine.snow} />
        </g>
      ))}
      <g className='s-hi'>
        {SNOW.map(([x, y], i) => (
          <circle key={i} cx={x} cy={y} r={i % 3 === 0 ? 0.7 : 0.45} />
        ))}
      </g>
    </>
  );
}

const BLOSSOMS = [
  [12, 43.4, 1, 's-hi'],
  [8, 45.6, 0.8, 's-5'],
  [20, 38.6, 1.1, 's-5'],
  [26, 30, 1, 's-hi'],
  [30.4, 33, 0.9, 's-5'],
  [37.4, 39, 1, 's-hi'],
  [42, 27, 1, 's-hi'],
  [46.6, 25.6, 0.8, 's-5'],
];

export function Spring({ id }) {
  return (
    <>
      <Sky id={id} />
      <Cloud x={36} y={47} s={1} tone='s-5' />
      <path className='s-4' d='M0 53 Q26 48 52 53 V60 H0 Z' />
      <path className='s-line-0' strokeWidth='1.5' d='M-1 48 C10 42 18 39 30 32 C36 28.6 40 27 46 26' />
      <path className='s-line-0' strokeWidth='0.9' d='M18 39 C20 34 22 32 26 30 M30 32 C32 36 34 38 38 39' />
      <path className='s-2' d='M15 41 q-1 -2.4 1 -3.6 q0.6 2.2 -1 3.6 Z M33 31 q2.4 -1 3.4 1 q-2.2 0.6 -3.4 -1 Z M40 27.6 q1 -2.4 3 -1.8 q-0.8 2 -3 1.8 Z' />
      {BLOSSOMS.map(([x, y, s, tone]) => (
        <Blossom key={`${x}-${y}`} x={x} y={y} s={s} tone={tone} />
      ))}
      <g className='s-hi'>
        <circle cx='34' cy='29.4' r='0.7' />
        <circle cx='23.6' cy='33.6' r='0.7' />
        <ellipse cx='14' cy='30' rx='0.8' ry='0.45' transform='rotate(30 14 30)' />
        <ellipse cx='7' cy='36' rx='0.8' ry='0.45' transform='rotate(-20 7 36)' />
        <ellipse cx='33' cy='46' rx='0.8' ry='0.45' transform='rotate(40 33 46)' />
      </g>
      <g className='s-0'>
        <path d='M21 15.4 Q24 13.4 30 14.6 L40 13.2 L33 15.6 L41 18 L30 17 Q24 17.8 21 15.4 Z' />
        <path d='M26 14.4 Q30 7 37 5.4 Q32 10 29 14.6 Z' />
        <path d='M26 16.8 Q29 22 35 24 Q31 19.6 29.4 16.8 Z' />
      </g>
    </>
  );
}

export function Summer({ id }) {
  return (
    <>
      <Sky id={id} />
      <circle cx='42' cy='11' r='4.4' className='s-gold' />
      <path className='s-4' d='M0 34 Q14 28 28 33 Q40 37 52 31 V60 H0 Z' />
      <path className='s-2' d='M0 38 Q26 34 52 38 V60 H0 Z' />
      <g className='s-gold'>
        {[3, 7, 11, 15, 19, 23, 27, 31, 35, 39, 43, 47, 51].map((x) => (
          <circle key={x} cx={x} cy={38.6 - (x % 8 === 3 ? 0.4 : 0)} r='1.2' />
        ))}
      </g>
      <g className='s-1'>
        {[3, 7, 11, 15, 19, 23, 27, 31, 35, 39, 43, 47, 51].map((x) => (
          <circle key={x} cx={x} cy='38.6' r='0.45' />
        ))}
      </g>
      {[5, 12, 19, 26, 33, 40, 47].map((x) => (
        <g key={x}>
          <circle cx={x} cy='43.4' r='2' className='s-gold' />
          <circle cx={x} cy='43.4' r='0.9' className='s-0' />
        </g>
      ))}
      <path className='s-line-0' strokeWidth='1.2' d='M14 50 V60 M36 54 V60' />
      <path className='s-1' d='M14 55 Q9 53 8 56 Q11 57 14 55 Z M36 57 Q41 55 42 58 Q39 59 36 57 Z' />
      <Sunflower x={14} y={46} r={5.4} />
      <Sunflower x={36} y={49} r={6.4} />
    </>
  );
}

const CANOPIES = [
  [6.8, 27, 6, 's-gold'],
  [3, 30, 3.4, 's-gold-dark'],
  [14.6, 29, 4.2, 's-gold-dark'],
  [10, 23.6, 3.6, 's-gold'],
  [45, 26, 6, 's-gold-dark'],
  [49, 30, 3.6, 's-gold'],
  [37.6, 30, 4, 's-gold'],
  [41, 22.6, 3.4, 's-gold'],
];

const LEAVES = [
  [20, 20, 30],
  [30, 16, -20],
  [33, 26, 50],
  [22, 44, 10],
  [28, 50, -40],
  [40, 46, 20],
  [17, 34, -30],
];

export function Autumn({ id }) {
  return (
    <>
      <Sky id={id} />
      <Cloud x={21} y={9} s={0.7} tone='s-5' />
      <path className='s-4' d='M0 34 Q14 30 26 33 Q40 30 52 34 V60 H0 Z' />
      <path className='s-2' d='M0 38 H52 V60 H0 Z' />
      <path className='s-5' d='M15 60 L24.4 35 H27.6 L37 60 Z' />
      <g className='s-0'>
        <rect x='6' y='30' width='1.6' height='14' />
        <rect x='14' y='32' width='1.2' height='10' />
        <rect x='44' y='30' width='1.6' height='14' />
        <rect x='37' y='33' width='1.2' height='9' />
      </g>
      {CANOPIES.map(([x, y, r, tone]) => (
        <circle key={`${x}-${y}`} cx={x} cy={y} r={r} className={tone} />
      ))}
      <g className='s-gold'>
        {LEAVES.map(([x, y, turn]) => (
          <ellipse key={`${x}-${y}`} cx={x} cy={y} rx='0.9' ry='0.5' transform={`rotate(${turn} ${x} ${y})`} />
        ))}
      </g>
      <g className='s-gold-dark'>
        <ellipse cx='24' cy='52' rx='0.9' ry='0.5' transform='rotate(20 24 52)' />
        <ellipse cx='30' cy='56' rx='0.9' ry='0.5' transform='rotate(-30 30 56)' />
        <ellipse cx='26.4' cy='42' rx='0.7' ry='0.4' />
      </g>
    </>
  );
}
