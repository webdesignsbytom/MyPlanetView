import React, { memo, useId } from 'react';
import { Cloud, Sky } from './stampScenes/ScenePieces';
import { H, W, facetStar, rays, sparkles, tree } from './stampScenes/sceneShapes';
import { Car, Bicycle, CableCar, Plane, Airship, Seaplane, Train } from './stampScenes/TransportScenes';
import { Lighthouse, Liner, RowingBoat, TallShip, Turtle, Whale } from './stampScenes/SeaScenes';
import { Aurora, Campfire, Desert, PalmIsland, Rainbow, Volcano, Waterfall } from './stampScenes/NatureScenes';
import { Autumn, Spring, Summer, Winter } from './stampScenes/SeasonScenes';
import { Compass, Globe, Passport, PostHorn, Suitcase, TreasureMap } from './stampScenes/ClassicScenes';
import { CamperVan, DogSled, Gondola, PaddleSteamer, Pigeon, Regatta, Rocket, Tram } from './stampScenes/JourneyScenes';
import { DeepSea, Flamingos, Giraffe, Hummingbird, Owl, Penguins, Stork } from './stampScenes/AnimalScenes';
import { Bridge, Castle, Fireworks, Harbour, Iceberg, Lanterns, Observatory, Terraces, Vineyard, Windmill } from './stampScenes/PlaceScenes';
import { LetterBox, Quill, Sealed, ShipInBottle, Telescope } from './stampScenes/KeepsakeScenes';

/**
 * The picture printed on a book's postage stamp (25 Dec 2026, the user: the line icons were "the
 * shitty svg icon style i dont like most"): a little scene filling the stamp's frame, printed in
 * tones of the stamp's own field (styles/scrapbook.css .scrap-postage-scene: s-0 darkest to s-hi
 * palest, and gold), like a vintage engraved stamp. Lines are only ever the darkest, the palest or
 * gold, so a red stamp never has red lines (the user's rule). The four books' drawings
 * (utils/scrapbook/scrapbookDesigns.js `postage`: mountains, a balloon, a star, a camera) and the
 * 30 more (the user: "do all 30"), by land and air, by sea, nature, the seasons and classic stamp
 * pictures, and 30 more again (the user: "do all of them"), by land, sea and air, animals, places
 * and classic things (art/stampScenes/); their stamp words and looks in
 * utils/scrapbook/stampScenes.js. The mountains for any other name. `part` (0 to 3) draws one
 * quarter of it, for a block of four with one picture across it (top left, top right, bottom
 * left, bottom right). Decorative: the stamp is aria-hidden.
 */

// The star's five points, each split in a light and a shaded facet
const STAR = { cx: 26, cy: 25, outer: 13, inner: 5.3 };
const STAR_FACETS = facetStar(STAR.cx, STAR.cy, 5, STAR.outer, STAR.inner);

// The sunburst behind the camera: 18 rays round the lens
const RAYS = rays(26, 35, 18, 60);

function Mountains({ id }) {
  return (
    <>
      <Sky id={id} top='3' bottom='5' />
      <circle cx='37' cy='15' r='6' className='s-hi' />
      <Cloud x={8} y={12} s={0.9} tone='s-5' />
      <path className='s-4' d='M0 38 L7 31 L12 34 L19 26 L25 32 L30 28 L36 33 L43 27 L52 34 V60 H0 Z' />
      <path className='s-2' d='M0 46 L9 35 L14 39 L24 21 L32 33 L36 30 L44 38 L52 34 V60 H0 Z' />
      <path className='s-1' d='M24 21 L32 33 L36 30 L44 38 L52 34 V60 H30 L27 38 L28 30 Z' fillOpacity='0.55' />
      <path className='s-hi' d='M24 21 L21.2 26 L22.8 25.2 L24 26.6 L25.4 25.1 L27.3 26 Z' />
      <path className='s-hi' d='M36 30 L33.3 32 L34.8 31.6 L36 32.4 L37 31.7 L38 32 Z' />
      <path className='s-1' d='M0 50 Q10 44 20 48 Q30 52 38 47 Q45 43 52 46 V60 H0 Z' />
      <path className='s-0' d={`${tree(7, 48.5)} ${tree(11.5, 47.5)} ${tree(42, 46.5)} ${tree(46, 47)}`} />
      <path className='s-4' d='M0 55 Q26 51 52 55 V60 H0 Z' />
      <path className='s-line-hi' strokeWidth='0.6' d='M9 56.6 h8 M29 57.4 h10 M17 58.8 h6' />
    </>
  );
}

function Balloon({ id }) {
  const envelope = 'M26 7 C16.5 7 12 14 12 21.5 C12 29.5 19 34 22.2 40 H29.8 C33 34 40 29.5 40 21.5 C40 14 35.5 7 26 7 Z';
  return (
    <>
      <Sky id={`${id}s`} top='3' bottom='5' />
      <defs>
        <clipPath id={`${id}c`}>
          <path d={envelope} />
        </clipPath>
      </defs>
      <Cloud x={4} y={20} s={0.85} tone='s-5' />
      <Cloud x={38} y={33} s={0.7} tone='s-hi' />
      <circle cx='43' cy='12' r='2.6' className='s-5' />
      <rect x='42.3' y='15.6' width='1.4' height='1.2' className='s-2' />
      <g clipPath={`url(#${id}c)`}>
        <rect x='10' y='5' width='32' height='36' className='s-4' />
        <ellipse cx='26' cy='23' rx='9.5' ry='19' className='s-hi' />
        <ellipse cx='26' cy='23' rx='5.4' ry='19' className='s-4' />
        <ellipse cx='26' cy='23' rx='1.8' ry='19' className='s-hi' />
        <path className='s-1' d='M33 8 C41 14 42 28 31 40 H42 V5 Z' fillOpacity='0.35' />
        <rect x='10' y='35' width='32' height='6' className='s-2' />
      </g>
      <path className='s-line-0' strokeWidth='0.6' d='M22.6 40 L24 45.5 M29.4 40 L28 45.5 M26 40 V45.5' />
      <rect x='23.6' y='45.5' width='4.8' height='3.8' rx='0.7' className='s-1' />
      <rect x='23.2' y='45.2' width='5.6' height='1' rx='0.4' className='s-2' />
      <path className='s-2' d='M0 52 Q14 47 28 51 Q40 54 52 50 V60 H0 Z' />
      <path className='s-1' d='M0 56 Q22 53 52 57 V60 H0 Z' />
    </>
  );
}

function Star({ id }) {
  return (
    <>
      <Sky id={id} top='1' bottom='3' />
      <circle cx={STAR.cx} cy={STAR.cy} r='17' className='s-4' fillOpacity='0.25' />
      <path className='s-hi' d={sparkles([[8, 11, 1.3], [44, 9, 1.1], [43, 22, 0.9], [9, 31, 0.9], [46, 36, 1.2], [17, 5, 0.8]])} />
      {STAR_FACETS.map((facet, k) => (
        <g key={k}>
          <path className='s-gold' d={facet.light} />
          <path className='s-gold-dark' d={facet.dark} />
        </g>
      ))}
      <path className='s-2' d='M0 48 Q14 42 26 47 Q38 51 52 45 V60 H0 Z' />
      <path className='s-0' d='M0 53 Q20 49 34 53 Q44 56 52 52 V60 H0 Z' />
      <path className='s-0' d='M37.4 50.2 L40.5 47.4 L43.6 50.2 V54 H37.4 Z' />
      <rect x='39.7' y='50.8' width='1.6' height='1.4' className='s-gold' />
    </>
  );
}

function Camera() {
  return (
    <>
      <rect width={W} height={H} className='s-3' />
      <path className='s-ray' d={RAYS} />
      <rect y='50' width={W} height='10' className='s-2' />
      <rect y='49.5' width={W} height='0.8' className='s-4' />
      <path className='s-5' d='M18 24.5 L21 18.5 H31 L34 24.5 Z' />
      <rect x='23' y='20' width='6' height='2.6' rx='0.6' className='s-1' />
      <rect x='36' y='21.5' width='4.5' height='3' rx='0.8' className='s-4' />
      <rect x='11' y='22' width='5' height='2.5' rx='0.8' className='s-4' />
      <rect x='8' y='24' width='36' height='23' rx='3' className='s-0' />
      <rect x='8' y='24' width='36' height='6' rx='3' className='s-5' />
      <rect x='8' y='27' width='36' height='3' className='s-5' />
      <rect x='8.8' y='24.6' width='34.4' height='0.8' rx='0.4' className='s-hi' />
      <rect x='8' y='29.4' width='36' height='0.6' className='s-4' />
      <rect x='11' y='32' width='5' height='3' rx='0.6' className='s-4' />
      <circle cx='26' cy='36' r='10' className='s-5' />
      <circle cx='26' cy='36' r='8.6' className='s-4' />
      <circle cx='26' cy='36' r='7.6' className='s-1' />
      <circle cx='26' cy='36' r='5.4' className='s-3' />
      <circle cx='26' cy='36' r='3.2' className='s-0' />
      <circle cx='23.6' cy='33.6' r='1.5' className='s-hi' />
      <circle cx='28.4' cy='38.4' r='0.7' className='s-hi' />
    </>
  );
}

// Every scene by its name (the stamp words' keys in utils/scrapbook/stampScenes.js)
const SCENES = {
  mountains: Mountains,
  balloon: Balloon,
  star: Star,
  camera: Camera,
  train: Train,
  plane: Plane,
  airship: Airship,
  seaplane: Seaplane,
  car: Car,
  bicycle: Bicycle,
  'cable-car': CableCar,
  lighthouse: Lighthouse,
  'tall-ship': TallShip,
  liner: Liner,
  whale: Whale,
  turtle: Turtle,
  'rowing-boat': RowingBoat,
  'palm-island': PalmIsland,
  desert: Desert,
  waterfall: Waterfall,
  volcano: Volcano,
  aurora: Aurora,
  campfire: Campfire,
  rainbow: Rainbow,
  winter: Winter,
  spring: Spring,
  summer: Summer,
  autumn: Autumn,
  compass: Compass,
  globe: Globe,
  suitcase: Suitcase,
  passport: Passport,
  'post-horn': PostHorn,
  'treasure-map': TreasureMap,
  'paddle-steamer': PaddleSteamer,
  tram: Tram,
  'camper-van': CamperVan,
  gondola: Gondola,
  'dog-sled': DogSled,
  rocket: Rocket,
  regatta: Regatta,
  pigeon: Pigeon,
  penguins: Penguins,
  flamingos: Flamingos,
  hummingbird: Hummingbird,
  owl: Owl,
  giraffe: Giraffe,
  'deep-sea': DeepSea,
  stork: Stork,
  windmill: Windmill,
  terraces: Terraces,
  lanterns: Lanterns,
  fireworks: Fireworks,
  castle: Castle,
  bridge: Bridge,
  harbour: Harbour,
  vineyard: Vineyard,
  iceberg: Iceberg,
  observatory: Observatory,
  'letter-box': LetterBox,
  sealed: Sealed,
  quill: Quill,
  telescope: Telescope,
  'ship-in-bottle': ShipInBottle,
};

// A quarter of the scene's canvas, for one stamp of a block of four
const quarter = (part) => `${(part % 2) * (W / 2)} ${Math.floor(part / 2) * (H / 2)} ${W / 2} ${H / 2}`;

function StampScene({ name, part = null }) {
  const id = `ss${useId().replace(/[^a-zA-Z0-9_-]/g, '')}`;
  const scene = SCENES[name] ? name : 'mountains';
  const Scene = SCENES[scene];
  return (
    <svg
      viewBox={part === null ? `0 0 ${W} ${H}` : quarter(part)}
      preserveAspectRatio='xMidYMid slice'
      className='scrap-postage-scene'
      data-stamp-scene={scene}
      data-part={part === null ? undefined : part}
      focusable='false'
    >
      <Scene id={id} />
    </svg>
  );
}

export default memo(StampScene);
