import React from 'react';
import { Cloud, Sky } from './ScenePieces';
import { fish, gull, rays, sparkles, tree } from './sceneShapes';

// Postage stamp scenes of animals (art/StampScene.jsx; 25 Dec 2026, the user: "do all of them"):
// penguins on an ice floe, flamingos in a lagoon, a hummingbird at a flower, an owl under the
// moon, a giraffe by an acacia, an octopus and seahorses on a reef, a stork with a letter.

/** A penguin standing on (x, y), `h` tall, facing right (or left, `flip`). */
function Penguin({ x, y, h, flip = false }) {
  const s = h / 12;
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>
      <path className='s-0' d='M-3 -7 Q-5.6 -4 -5 -1.6 Q-3.6 -3.2 -2.6 -4.6 Z' />
      <path className='s-0' d='M0 -12 Q3 -12 3.2 -8.6 Q4.6 -4.6 3.6 -1 Q3 0 0 0 Q-3 0 -3.6 -1 Q-4.6 -4.6 -3.2 -8.6 Q-3 -12 0 -12 Z' />
      <path className='s-hi' d='M0.6 -9 Q2.6 -8.4 2.6 -5 Q2.8 -1.6 1 -0.8 Q-1.4 -0.6 -1.6 -3 Q-1.6 -7 0.6 -9 Z' />
      <path className='s-gold' d='M2.6 -10.6 L4.8 -10 L2.6 -9.4 Z' />
      <circle cx='1.4' cy='-10.4' r='0.5' className='s-hi' />
      <path className='s-gold' d='M-2 0 H0.4 L1 0.7 H-2.2 Z M0.8 0 H3 L3.6 0.7 H0.6 Z' />
    </g>
  );
}

export function Penguins({ id }) {
  return (
    <>
      <Sky id={id} top='3' bottom='5' />
      <circle cx='38' cy='13' r='4' className='s-hi' fillOpacity='0.9' />
      <path className='s-5' d='M2 36.4 L7 28 L11 32 L14 27 L19 36.4 Z M35 36.4 L40 30 L45 33 L50 36.4 Z' />
      <rect y='36' width='52' height='24' className='s-2' />
      <path className='s-line-hi' strokeWidth='0.45' strokeOpacity='0.7' d='M3 39 H12 M40 40 H49 M4 55 H14 M34 56 H46' />
      <path className='s-hi' d='M4 47 L8 41.4 H46 L49 47 Q26 49.6 4 47 Z' />
      <path className='s-5' d='M4 47 Q26 49.6 49 47 L47.6 50.4 Q26 52.6 6 50.4 Z' />
      <path className='s-4' fillOpacity='0.6' d='M8 51 Q26 53 46 51 L44 52.6 Q26 54.4 10 52.6 Z' />
      <Penguin x={15} y={45.6} h={11} />
      <Penguin x={25} y={46} h={13.4} />
      <Penguin x={36} y={45.4} h={10.4} flip />
      <Penguin x={30.6} y={46.2} h={5.6} />
    </>
  );
}

/** A flamingo on one leg, its foot on (x, y). */
function Flamingo({ x, y, s = 1 }) {
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <path className='s-line-0' strokeWidth='0.45' d='M0 0 V-12.4 M0 -7.6 L-2.6 -9.6 L0 -11' />
      <path className='s-hi' d='M-6.6 -14.6 L-8.8 -13.2 L-6 -13.4 Z' />
      <path className='s-hi' d='M-5 -15.6 Q-1 -18.6 3 -15.8 Q4 -13.6 1.6 -12.4 Q-2.6 -11.6 -5.4 -13 Q-6.8 -13.8 -5 -15.6 Z' />
      <path className='s-5' d='M-4.6 -15.2 Q-1 -17.4 2 -15.4 Q-0.6 -14 -4 -13.8 Z' />
      <path className='s-line-hi' strokeWidth='1.1' d='M2.2 -15.4 Q4.6 -18 3.4 -21 Q2.4 -24 4.4 -25.4' />
      <circle cx='5' cy='-25.8' r='1.3' className='s-hi' />
      <path className='s-0' d='M5.8 -26.6 Q8.2 -26.2 7.8 -24 L7 -23.6 Q7 -25 5.6 -25.2 Z' />
      <circle cx='4.8' cy='-26.2' r='0.3' className='s-0' />
    </g>
  );
}

export function Flamingos({ id }) {
  return (
    <>
      <Sky id={id} top='3' bottom='5' />
      <circle cx='12' cy='17' r='5' className='s-gold' fillOpacity='0.9' />
      <path className='s-2' d='M0 34 Q12 28 24 32 T52 30 V36 H0 Z' />
      <path className='s-1' d={`${tree(40, 33, 4)} ${tree(44, 32.4, 5)} ${tree(48, 33, 3.4)}`} />
      <rect y='35' width='52' height='25' className='s-4' />
      <path className='s-gold' fillOpacity='0.6' d='M7 37.4 H17 V38 H7 Z M8.6 39.6 H15.4 V40.1 H8.6 Z' />
      <path className='s-line-hi' strokeWidth='0.45' strokeOpacity='0.7' d='M3 44 H11 M38 43 H48 M6 56 H16' />
      <ellipse cx='26' cy='48.6' rx='3.6' ry='0.8' fill='none' className='s-line-hi' strokeWidth='0.4' />
      <ellipse cx='38' cy='51.6' rx='3' ry='0.7' fill='none' className='s-line-hi' strokeWidth='0.4' />
      <Flamingo x={26} y={48.4} />
      <Flamingo x={38} y={51.4} s={0.78} />
      <path className='s-line-0' strokeWidth='0.5' d='M3 60 V48 M5 60 V50 M7 60 V47 M47 60 V50 M49 60 V48' />
    </>
  );
}

export function Hummingbird({ id }) {
  return (
    <>
      <Sky id={id} top='3' bottom='5' />
      <circle cx='26' cy='30' r='16' className='s-4' fillOpacity='0.35' />
      <path className='s-line-0' strokeWidth='0.7' d='M17 58 Q18.6 47 17.6 39' />
      <path className='s-1' d='M8 50 Q13 39 22 41 Q16 45 8 50 Z M18.6 52 Q22 43 31 45 Q25 47 18.6 52 Z' />
      <path className='s-hi' d='M17.4 39.4 Q14 35 14.4 30.6 Q17.6 29 21.4 31 Q20.6 35.4 17.4 39.4 Z' />
      <path className='s-5' d='M13.6 30.8 Q15 28 17.4 29.4 Q19.4 27.6 22.4 30.4 Q19 31.4 17.6 30.6 Q15.6 31.6 13.6 30.8 Z' />
      <path className='s-line-gold' strokeWidth='0.45' d='M18 30.6 L19.6 27.6 M18.6 30.8 L21.2 28.6' />
      <path className='s-hi' fillOpacity='0.55' d='M31.4 24 Q29.6 15 33.6 11.6 Q35 18 33.4 24.4 Z' />
      <path className='s-hi' fillOpacity='0.35' d='M33.2 24.2 Q37 16.6 42 15.6 Q40 20.6 34.4 25 Z' />
      <path className='s-0' d='M36.6 26 L41.6 30.4 L40.2 26.8 Z' />
      <path className='s-1' d='M29.6 24.4 Q34.4 22.2 37.6 25 Q36.6 28.8 31.4 29.4 Q28.2 29 27.4 27 Q27.8 25.2 29.6 24.4 Z' />
      <circle cx='28.8' cy='24.8' r='2.1' className='s-1' />
      <path className='s-gold' d='M27.4 26 Q28.6 28.2 30.8 27.8 Q29.2 26.6 28.6 25.4 Z' />
      <path className='s-line-0' strokeWidth='0.5' d='M26.8 25 L20.6 30' />
      <circle cx='28.6' cy='24.2' r='0.4' className='s-hi' />
    </>
  );
}

export function Owl({ id }) {
  return (
    <>
      <Sky id={id} top='1' bottom='3' />
      <path className='s-hi' d={sparkles([[10, 16, 0.8], [42, 18, 0.7], [13, 38, 0.5], [41, 38, 0.6], [34, 8, 0.5]])} />
      <circle cx='26' cy='24' r='12' className='s-hi' fillOpacity='0.95' />
      <g className='s-5'>
        <circle cx='20' cy='18.6' r='1.6' />
        <circle cx='32' cy='28.6' r='1.2' />
        <circle cx='30' cy='16.6' r='0.9' />
      </g>
      <path className='s-0' d='M0 44 Q14 41 30 42.6 Q42 43.4 52 40 V42.6 Q42 45.6 30 45.2 Q14 44.4 0 46.6 Z' />
      <path className='s-0' d='M40 42.4 Q44 38 47 37.6 Q44.6 39.8 41.6 43 Z' />
      <ellipse cx='46.6' cy='36.8' rx='2' ry='1' transform='rotate(-30 46.6 36.8)' className='s-1' />
      <ellipse cx='8' cy='43.4' rx='2.2' ry='1' transform='rotate(20 8 43.4)' className='s-1' />
      <path className='s-1' d='M19.6 24.6 L19 20 L22.6 23 Z M32.4 24.6 L33 20 L29.4 23 Z' />
      <path className='s-1' d='M26 22 Q33 22 33.4 31 Q33.6 38 30.4 42.4 H21.6 Q18.4 38 18.6 31 Q19 22 26 22 Z' />
      <path className='s-0' d='M18.8 29 Q17 35 20.4 41.6 Q21.8 36 21 30 Z M33.2 29 Q35 35 31.6 41.6 Q30.2 36 31 30 Z' />
      <path className='s-2' d='M26 31 Q30.4 31 30.6 36 Q30.4 40.6 26 41.6 Q21.6 40.6 21.4 36 Q21.6 31 26 31 Z' />
      <path className='s-line-0' strokeWidth='0.35' d='M23.4 34 l1 0.8 l1 -0.8 M26.6 34 l1 0.8 l1 -0.8 M25 36.6 l1 0.8 l1 -0.8 M22.6 37.4 l1 0.8 l1 -0.8 M27.4 37.4 l1 0.8 l1 -0.8' />
      <circle cx='23' cy='27.4' r='3' className='s-4' />
      <circle cx='29' cy='27.4' r='3' className='s-4' />
      <circle cx='23' cy='27.4' r='1.8' className='s-gold' />
      <circle cx='29' cy='27.4' r='1.8' className='s-gold' />
      <circle cx='23' cy='27.4' r='0.9' className='s-0' />
      <circle cx='29' cy='27.4' r='0.9' className='s-0' />
      <circle cx='22.6' cy='27' r='0.3' className='s-hi' />
      <circle cx='28.6' cy='27' r='0.3' className='s-hi' />
      <path className='s-gold-dark' d='M25 29.6 H27 L26 31.8 Z' />
      <path className='s-gold-dark' d='M22.6 42 h2.2 v1.1 h-2.2 Z M27.2 42 h2.2 v1.1 h-2.2 Z' />
    </>
  );
}

export function Giraffe({ id }) {
  return (
    <>
      <Sky id={id} top='2' bottom='5' />
      <circle cx='31' cy='40' r='9' className='s-gold' />
      <path className='s-line-0' strokeWidth='0.4' d={`${gull(9, 10, 0.6)} ${gull(15, 13, 0.45)}`} />
      <path className='s-1' d='M0 44 Q26 41.6 52 44 V60 H0 Z' />
      <path className='s-0' d='M4 44 Q6 41.6 9 42.2 Q11 41.6 12 43.6 Z M46 44 Q47.6 42.4 50 42.8 Q51.6 43 52 44 Z' />
      <path className='s-0' d='M36 44.4 L37 33 L34 28.4 H35.4 L38 31.6 L40.6 27.6 H42 L38.8 33.6 L39 44.4 Z' />
      <path className='s-0' d='M25.6 28 Q30 23 40 23.6 Q50 23 51.4 27.4 Q46 29.6 38 29 Q30 29.8 25.6 28 Z' />
      <path className='s-0' d='M10 33.6 Q14 31.6 20 32.4 Q22 33 22 36.4 Q21 38.6 17 38.6 H12 Q9.4 38 9.6 35.6 Z' />
      <path className='s-0' d='M19 33.6 L24.4 18.6 L26.6 19.6 L22 35 Z' />
      <path className='s-0' d='M23.6 18.6 Q25 16.4 28 17.4 L29.8 18.8 Q28.6 20.2 26.4 20 Q24.6 20.6 23.6 18.6 Z' />
      <path className='s-line-0' strokeWidth='0.45' d='M24.6 17.6 V15.6 M25.8 17.2 V15.2 M9.8 34.6 Q8.4 37 8.6 40.4' />
      <path className='s-0' d='M10.4 38 h1.2 l0.2 8 h-1.2 Z M12.6 38 h1.2 l-0.2 8 h-1.2 Z M18 38 h1.2 l0.4 8 h-1.2 Z M20 37.6 h1.2 l0.2 8.4 h-1.2 Z' />
      <g className='s-2' fillOpacity='0.7'>
        <circle cx='13' cy='35' r='0.9' />
        <circle cx='16.4' cy='34.4' r='1' />
        <circle cx='19.4' cy='35.6' r='0.8' />
        <circle cx='21.6' cy='29' r='0.7' />
        <circle cx='23' cy='24.6' r='0.6' />
      </g>
      <path className='s-line-0' strokeWidth='0.4' d='M2 49 l0.6 -2 l0.6 2 M30 52 l0.6 -2 l0.6 2 M44 50 l0.6 -2 l0.6 2' />
    </>
  );
}

/** A seahorse facing right, the top of its head at (x, y). */
function Seahorse({ x, y, s = 1 }) {
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <path className='s-gold-dark' d='M-0.9 2 L-2.4 2.6 L-0.9 3.4 Z M-0.7 4 L-2.2 4.6 L-0.7 5.2 Z' />
      <path className='s-gold' d='M0 0 Q2 -1.4 3.4 0 L6 -0.4 V0.8 L3.6 1.4 Q4.2 4 2.8 6.8 Q1.6 8.6 0 8 Q-1.4 7.2 -0.8 4.6 Q-0.2 2.6 -1 1.6 Q-1.2 0.4 0 0 Z' />
      <path className='s-line-gold' strokeWidth='1' d='M0.4 7.6 Q-0.4 10.6 1.6 11.4 Q3.2 11.6 3 10 Q2.6 9 1.6 9.6' />
      <circle cx='1.8' cy='0.4' r='0.35' className='s-0' />
    </g>
  );
}

export function DeepSea({ id }) {
  return (
    <>
      <Sky id={id} top='4' bottom='1' />
      <path className='s-ray' d={rays(26, -10, 14, 90)} />
      <path className='s-hi' fillOpacity='0.8' d={`${fish(38, 12, 0.5)} ${fish(43, 16, 0.4)} ${fish(6, 44, 0.45)}`} />
      <path className='s-0' d='M0 52 Q12 48 24 51 T52 50 V60 H0 Z' />
      <path className='s-line-gold' strokeWidth='1.1' d='M8 52 V44 M8 47.4 L5 43.6 M8 46.4 L11 42.6 M44 51 V45 M44 48 L47 45.4 M44 47 L41.4 44' />
      <path className='s-1' d='M16 52 Q14 46 16 42 Q17 47 18 52 Z M19 52 Q20 47 18.6 43 Q21 46 21.4 52 Z M34 51 Q33 46 35 42.6 Q35.6 47 36.4 51 Z' />
      <circle cx='29' cy='50.6' r='1.8' className='s-gold-dark' />
      <circle cx='31.4' cy='51.4' r='1.2' className='s-gold-dark' />
      <g className='s-5'>
        <path d='M15.6 27 Q11 32 8 31 Q6.2 30 7.6 28.6 Q9.6 29.6 12 27.4 Q13.6 26 14.6 25.4 Z' />
        <path d='M17 28.6 Q14.6 35 11 36.6 Q9 37 9.4 35.4 Q11.6 35.4 13.6 32 Q14.8 30 15 28 Z' />
        <path d='M19.4 29 Q19.6 36 17.6 39.4 Q16.4 41 15.4 39.6 Q17.4 38 17.6 34 Q17.6 31 17.6 29 Z' />
        <path d='M22.6 29 Q23.4 35 26 37.6 Q27.6 38.6 27.8 37 Q25.6 36 24.8 32.6 Q24.2 30.4 24.4 28.6 Z' />
        <path d='M25.4 27.4 Q29.4 31 32.6 30.6 Q34.4 30.2 33.4 28.8 Q31 29.6 28.6 27.6 Q27.4 26.4 26.6 25.6 Z' />
        <path d='M13.4 21 Q13.4 12.4 20.4 12.4 Q27.4 12.4 27.4 21 Q27.4 26 24.4 28.6 H16.4 Q13.4 26 13.4 21 Z' />
      </g>
      <path className='s-4' fillOpacity='0.6' d='M15.4 18 Q16.6 14 20.4 14 Q18 15.4 17.4 18.6 Z' />
      <g className='s-4'>
        <circle cx='10' cy='31.4' r='0.4' />
        <circle cx='12.4' cy='35' r='0.4' />
        <circle cx='17' cy='37.6' r='0.4' />
        <circle cx='26' cy='36' r='0.4' />
        <circle cx='31' cy='29.6' r='0.4' />
      </g>
      <circle cx='17.8' cy='23' r='1.2' className='s-0' />
      <circle cx='23' cy='23' r='1.2' className='s-0' />
      <circle cx='17.5' cy='22.6' r='0.35' className='s-hi' />
      <circle cx='22.7' cy='22.6' r='0.35' className='s-hi' />
      <Seahorse x={37} y={30} s={1.2} />
      <Seahorse x={43} y={34} s={0.85} />
      <g fill='none' className='s-line-hi' strokeWidth='0.35'>
        <circle cx='28' cy='10' r='0.7' />
        <circle cx='29.4' cy='6.6' r='0.9' />
        <circle cx='39.6' cy='26' r='0.5' />
        <circle cx='40.6' cy='23' r='0.7' />
      </g>
    </>
  );
}

export function Stork({ id }) {
  return (
    <>
      <Sky id={id} top='3' bottom='5' />
      <Cloud x={8} y={40} s={0.8} tone='s-5' />
      <Cloud x={33} y={15} s={0.6} tone='s-5' />
      <path className='s-0' d='M16 60 V52 L26 45 L36 52 V60 Z' />
      <path className='s-0' d='M30.4 48.6 V45 H32.6 V50.2 Z' />
      <rect x='24.2' y='53' width='3.6' height='3.4' className='s-gold' />
      <path className='s-5' d='M21.6 27 Q16 18 7 16.6 Q12.6 22 18 29 Z' />
      <path className='s-0' d='M7 16.6 Q9.6 17.6 12 19.6 L10 20.4 Q7.8 18.6 7 16.6 Z' />
      <path className='s-0' d='M17.6 29.4 L13.4 30.6 L17.8 31.4 Z' />
      <path className='s-line-gold' strokeWidth='0.5' d='M18.6 30.6 L12.6 33.8 M19 31.2 L13.2 34.6' />
      <ellipse cx='24' cy='28.8' rx='6.6' ry='2.6' transform='rotate(-6 24 28.8)' className='s-hi' />
      <path className='s-hi' d='M23.6 27.6 Q24 17.4 30 10.6 Q32 19.4 28.4 28 Z' />
      <path className='s-0' d='M30 10.6 Q31.4 13.4 31.4 16.4 L29.4 16 Q29.6 13 30 10.6 Z' />
      <path className='s-line-hi' strokeWidth='1.3' d='M29.6 27.6 Q32.6 26.8 34.8 25.8' />
      <circle cx='35.6' cy='25.4' r='1.4' className='s-hi' />
      <circle cx='35.9' cy='25' r='0.3' className='s-0' />
      <path className='s-gold' d='M36.8 24.9 L41.6 26.4 L36.8 26 Z' />
      <path className='s-line-0' strokeWidth='0.3' d='M39.4 26.2 V31' />
      <rect x='36.2' y='31' width='6.4' height='4.4' className='s-hi' />
      <path className='s-line-0' strokeWidth='0.35' d='M36.2 31 H42.6 V35.4 H36.2 Z M36.2 31 L39.4 33.4 L42.6 31' />
      <circle cx='39.4' cy='33.4' r='0.6' className='s-gold' />
    </>
  );
}
