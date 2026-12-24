import React, { useEffect, useId, useMemo, useRef, useState } from 'react';
// Icons
import { FaPencilAlt } from 'react-icons/fa';
// Styles: the lab's animations
import '@/styles/celebrationLab.css';
// Hooks
import useModalA11y from '@/hooks/useModalA11y';
import useCountryOutline from '@/hooks/useCountryOutline';
// Components
import Button from '@/components/common/Button';
import CountryStamp from '@/components/common/CountryStamp';
import PlaneArrow, { PLANE_ARROW_PATH } from '@/components/common/PlaneArrow';
import EntryStamp from '@/components/passport/EntryStamp';
import CelebrationPass from '@/components/map/celebration/CelebrationPass';
import CelebrationStars from '@/components/map/celebration/CelebrationStars';
import CountryCelebrationPicture from '@/components/map/celebration/CountryCelebrationPicture';
import LandmarkModelImage from '@/components/map/celebration/LandmarkModelImage';
// Utils
import { countryName } from '@/utils/map/countries';
import { burstStars, countryCelebrationTitle, countryPassWords, destinationWords, passLabel } from '@/utils/map/celebrations';
import { modelsForPlace } from '@/utils/map/celebrationModels';
import { pastelFill, pastelNumberFor } from '@/utils/map/visitStatus';
import { cityStampsFor } from '@/utils/countries/cityStamps';
import { FIREWORKS, boardRows, confettiPieces, worldZoom } from '@/utils/celebrationLab/celebrationLabOptions';

const NOTHING = () => {};

// The map's celebration screen's box and picture box (CelebrationDialog), so each is drawn at the
// map's own sizes: the picture beside the pass on a wide screen, above it on a phone
const DIALOG_BOX =
  'relative grid max-h-full w-full max-w-sm grid-rows-[auto_minmax(0,1fr)] justify-items-center lg:nophone:w-auto lg:nophone:max-w-none lg:nophone:grid-cols-[30rem_24rem] lg:nophone:grid-rows-[minmax(0,1fr)] lg:nophone:items-center lg:nophone:gap-x-4 min-[70rem]:nophone:[zoom:1.2] sideways:w-auto sideways:max-w-full sideways:grid-cols-[minmax(0,20rem)_minmax(0,24rem)] sideways:grid-rows-[minmax(0,1fr)] sideways:items-center sideways:gap-x-4';
const PICTURE_BOX =
  'relative grid h-56 w-full grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] place-items-center sideways:h-52 shortphone:h-48 nophone:h-52 lg:nophone:h-72';
// A picture's country over its landmarks, as today's (CountryCelebrationPicture)
const PICTURE_STACK = 'relative grid h-full w-full grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)_auto] gap-1 lg:nophone:max-w-80';
// One cell, its layers on top of each other
const LAYERS = 'relative grid min-h-0 grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] place-items-center';
const LAYER = 'col-start-1 row-start-1 grid h-full w-full min-h-0';

// The outline's looks: its own colour (as the map's), the map's plain land before it's visited, a
// cream edge alone (being drawn), and a faint print on a passport's page
const TONES = {
  pale: 'fill-map-land stroke-map-land-edge',
  edge: 'fill-none stroke-atlas-cream',
  watermark: 'fill-poster-ink/10 stroke-none',
};

/** The country's outline, filling its box; `draw` draws its edge as it comes (pathLength 1) */
function OutlineSvg({ outline, code, tone = 'colour', draw = false, className = '' }) {
  if (!outline) return null;
  const [, , width, height] = outline.viewBox.split(' ').map(Number);
  const look = tone === 'colour' ? `${pastelFill(pastelNumberFor(code))} stroke-map-land-edge` : TONES[tone];
  return (
    <svg viewBox={outline.viewBox} preserveAspectRatio='xMidYMid meet' className={`h-full w-full min-h-0 overflow-visible ${className}`}>
      <g
        data-code={tone === 'colour' ? code : undefined}
        className={`${look} ${draw ? 'cl-draw-edges' : ''}`}
        strokeWidth={Math.max(width, height) / 200}
        strokeLinejoin='round'
      >
        {outline.paths.map((d, i) => (
          <path key={i} d={d} pathLength={draw ? 1 : undefined} />
        ))}
      </g>
    </svg>
  );
}

// Today's stars (CelebrationStars), coming out `start` seconds in
const STAR = 'M12 1.5l3.1 6.9 7.4.8-5.6 5 1.6 7.3L12 17.8l-6.5 3.7 1.6-7.3-5.6-5 7.4-.8z';
const RAYS = Array.from({ length: 16 }, (_, index) => {
  const at = (index / 16) * Math.PI * 2;
  const point = (angle) => `${Math.round(Math.cos(angle) * 1400) / 10},${Math.round(Math.sin(angle) * 1400) / 10}`;
  return `0,0 ${point(at - 0.07)} ${point(at + 0.07)}`;
});

function LabStars({ seed, start = 0 }) {
  const fadeId = useId();
  const stars = useMemo(() => burstStars(seed), [seed]);
  const startMs = Math.round(start * 1000);
  return (
    <div aria-hidden='true' className='pointer-events-none absolute inset-0 grid place-items-center'>
      <span className='cl-fade-in absolute grid place-items-center' style={{ '--fade-delay': `${start}s` }}>
        <svg viewBox='-100 -100 200 200' className='h-[26rem] w-[26rem] max-w-none text-poster-gold-light opacity-60 motion-safe:animate-rays-turn'>
          <defs>
            <radialGradient id={fadeId} cx='0' cy='0' r='100' gradientUnits='userSpaceOnUse'>
              <stop offset='0.15' stopColor='currentColor' stopOpacity='0.7' />
              <stop offset='1' stopColor='currentColor' stopOpacity='0' />
            </radialGradient>
          </defs>
          <g fill={`url(#${fadeId})`}>
            {RAYS.map((points) => (
              <polygon key={points} points={points} />
            ))}
          </g>
        </svg>
      </span>
      {stars.map((star) => (
        <span
          key={star.id}
          className='absolute grid [transform:translate(var(--star-x),var(--star-y))_rotate(var(--star-spin))] motion-safe:animate-star-burst'
          style={{
            '--star-x': `${star.x}rem`,
            '--star-y': `${star.y}rem`,
            '--star-spin': `${star.spin}deg`,
            '--star-delay': `${star.delay + startMs}ms`,
            width: `${star.size}rem`,
            height: `${star.size}rem`,
          }}
        >
          <svg viewBox='0 0 24 24' className={`h-full w-full drop-shadow ${star.ink}`}>
            <path d={STAR} fill='currentColor' />
          </svg>
        </span>
      ))}
    </div>
  );
}

/** The country's landmarks in a row, the tallest first, popping up one after another from `start` */
function ModelRow({ models, start, step = 0.15, scale = 4, className = '' }) {
  if (!models.length) return null;
  return (
    <div className={`relative grid grid-flow-col items-end justify-center gap-1 ${className}`}>
      {models.map((model, i) => (
        <span key={model.id} className='cl-pop grid' style={{ '--pop-delay': `${start + i * step}s` }}>
          <LandmarkModelImage model={model} height={Math.round(scale * model.size * 10) / 10} />
        </span>
      ))}
    </div>
  );
}

// The size of a box, kept up to date
function useBoxSize(ref) {
  const [size, setSize] = useState(null);
  useEffect(() => {
    const box = ref.current;
    if (!box) return undefined;
    const watch = new ResizeObserver(([entry]) => setSize({ width: entry.contentRect.width, height: entry.contentRect.height }));
    watch.observe(box);
    return () => watch.disconnect();
  }, [ref]);
  return size;
}

/* ---------- Today's, to compare ---------- */

function TodayPicture({ code, name, models }) {
  return (
    <>
      <CelebrationStars seed={code} />
      <div className='relative grid h-full w-full grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] lg:nophone:max-w-80'>
        <CountryCelebrationPicture code={code} name={name} models={models} />
      </div>
    </>
  );
}

/* ---------- 1 Touchdown ---------- */

// The flight: an arc of a circle 300 across round (-150, 259.8), from off the picture's left to
// its middle, (0, 0), where the country is. The plane's group turns about that middle from -20°
// to 30°, so the plane follows the arc nose first
const ARC = 'M -252.6 -22.1 A 300 300 0 0 1 0 0';

function TouchdownPicture({ code, outline, models }) {
  const maskId = useId();
  return (
    <>
      <LabStars seed={code} start={1.65} />
      <div className={PICTURE_STACK}>
        <div className={LAYERS}>
          {/* The country waiting in the map's plain land colour, then its own spreading from the middle */}
          <div className={LAYER}>
            <OutlineSvg outline={outline} code={code} tone='pale' />
          </div>
          <div className={`${LAYER} cl-flood`}>
            <OutlineSvg outline={outline} code={code} />
          </div>
          <span className='cl-ring absolute left-1/2 top-1/2 size-16 -translate-1/2 rounded-full border-2 border-poster-gold-light' />
          <span className='cl-ring absolute left-1/2 top-1/2 size-16 -translate-1/2 rounded-full border-2 border-poster-cream' style={{ '--ring-delay': '1.8s' }} />
          <svg viewBox='-150 -60 300 120' className='pointer-events-none absolute inset-0 h-full w-full overflow-visible'>
            <defs>
              <mask id={maskId} maskUnits='userSpaceOnUse' x='-400' y='-300' width='800' height='600'>
                <path d={ARC} pathLength='1' fill='none' strokeWidth='8' className='cl-trail-draw stroke-photo-white' />
              </mask>
            </defs>
            <path d={ARC} fill='none' mask={`url(#${maskId})`} strokeWidth='1.6' strokeDasharray='5 5' strokeLinecap='round' className='stroke-poster-gold-light' />
            <g transform='translate(-150 259.8)'>
              <g className='cl-fly'>
                <g transform='translate(0 -300)'>
                  <g className='cl-plane'>
                    <path d={PLANE_ARROW_PATH} transform='scale(1.25) translate(-11.65 -12)' className='fill-atlas-cream' />
                  </g>
                </g>
              </g>
            </g>
          </svg>
        </div>
        <ModelRow models={models} start={2.0} />
      </div>
    </>
  );
}

/* ---------- 2 Coloured in ---------- */

function ColourInPicture({ code, outline, models }) {
  return (
    <div className={PICTURE_STACK}>
      <div className={LAYERS}>
        <div className={LAYER}>
          <OutlineSvg outline={outline} code={code} tone='edge' draw />
        </div>
        <div className={`${LAYER} cl-colour-in`}>
          <OutlineSvg outline={outline} code={code} />
        </div>
        {/* The pencil, its point on the colour's front, scribbling up and down as it goes */}
        <div className='cl-pencil-sweep pointer-events-none absolute inset-0 grid place-items-center'>
          <span className='cl-pencil grid'>
            <FaPencilAlt className='size-8 translate-x-1/2 -translate-y-1/2 text-poster-gold-light drop-shadow' />
          </span>
        </div>
      </div>
      <ModelRow models={models} start={2.35} />
    </div>
  );
}

// Paper confetti falling over the whole screen, from `start` seconds in
function ConfettiStage({ code, start = 2.2 }) {
  const pieces = useMemo(() => confettiPieces(code), [code]);
  return (
    <div aria-hidden='true' className='pointer-events-none absolute inset-0 overflow-hidden [perspective:40rem]'>
      {pieces.map((piece) => (
        <span
          key={piece.id}
          className='cl-confetti absolute top-[-1.5rem] grid'
          style={{
            left: `${piece.left}%`,
            '--c-delay': `${Math.round(start * 1000) + piece.delay}ms`,
            '--c-dur': `${piece.duration}ms`,
            '--c-drift': `${piece.drift}rem`,
            '--c-spin': `${piece.spin}deg`,
            '--c-flutter': `${piece.flutter}ms`,
          }}
        >
          <span
            className={`cl-flutter block ${piece.ink} ${piece.round ? 'rounded-full' : 'rounded-[1px]'}`}
            style={{ width: `${piece.width}rem`, height: `${piece.round ? piece.width : piece.width * 0.5}rem` }}
          />
        </span>
      ))}
    </div>
  );
}

/* ---------- 3 Zoom from the world ---------- */

function WorldPicture({ code, outline, models }) {
  const cellRef = useRef(null);
  const size = useBoxSize(cellRef);
  const zoom = outline && size?.width ? worldZoom(outline.viewBox, size.width, size.height) : null;
  return (
    <>
      <LabStars seed={code} start={2.15} />
      <div className={PICTURE_STACK}>
        <div ref={cellRef} className={LAYERS}>
          {/* The world map, as wide as the picture, the country in its colour in its place; it
              grows about the country until the country is as big as its outline below, and fades */}
          {zoom ? (
            <div
              className='cl-world pointer-events-none absolute inset-x-0 top-1/2 aspect-[2000/840] -translate-y-1/2'
              style={{ '--ox': `${zoom.ox}%`, '--oy': `${zoom.oy}%`, '--zk': zoom.scale }}
            >
              <span className='absolute inset-0 rounded-md bg-map-sea shadow-paper' />
              <span className='cl-world-mask cl-world-land absolute inset-0 bg-map-land' />
              <span className='cl-world-mask cl-world-edges absolute inset-0 bg-map-land-edge' />
              <svg viewBox='0 10 2000 840' className='absolute inset-0 h-full w-full overflow-visible'>
                <g data-code={code} className={`${pastelFill(pastelNumberFor(code))} stroke-map-land-edge`}>
                  {outline.paths.map((d, i) => (
                    <path key={i} d={d} strokeWidth={1} vectorEffect='non-scaling-stroke' />
                  ))}
                </g>
              </svg>
              <span
                className='cl-world-pulse absolute size-10 -translate-1/2 rounded-full border-2 border-poster-gold-light'
                style={{ left: `${zoom.ox}%`, top: `${zoom.oy}%` }}
              />
            </div>
          ) : null}
          {/* The country drawn sharp at the size the zoom ends at (80% of the picture), lifting off */}
          <div className='cl-land absolute inset-[10%] grid drop-shadow-xl'>
            <OutlineSvg outline={outline} code={code} />
          </div>
        </div>
        <ModelRow models={models} start={2.45} />
      </div>
    </>
  );
}

/* ---------- 4 Arrivals board ---------- */

// Each of a row's letters flaps over this long after the one before it (the map's "can't be
// opened" board's own step, FlightDelayed)
const FLAP_STEP = 0.07;
const STATUS = 'LANDED';

// When the board's rows flap over, when the country comes up under it, and when the stamp comes
// down, by the name's length
function boardTimes(name) {
  const rows = boardRows(name);
  const width = Math.max(8, ...rows.map((row) => row.length));
  const status = 0.3 + (rows.length - 1) * 0.2 + width * FLAP_STEP - 0.1;
  const outline = status + STATUS.length * FLAP_STEP + 0.2;
  return { rows, width, status, outline, slam: outline + 0.8 };
}

function Flaps({ text, width, delay, className = '' }) {
  const letters = text.padEnd(width, ' ').split('');
  return (
    <span className={`grid grid-flow-col justify-start gap-0.5 ${className}`}>
      {letters.map((letter, i) => (
        <span
          // The tiles are places on the board, so their place is their key
          key={i}
          className='flap-tile grid h-5 w-3.5 place-items-center text-[0.7rem] sm:h-6 sm:w-4 sm:text-xs motion-safe:animate-flap-in'
          style={{ '--flap-delay': `${Math.round((delay + i * FLAP_STEP) * 1000)}ms` }}
        >
          {letter === ' ' ? '\u00A0' : letter}
        </span>
      ))}
    </span>
  );
}

function BoardPicture({ code, name, outline, models }) {
  const times = boardTimes(name);
  return (
    <>
      <LabStars seed={code} start={times.outline + 0.15} />
      <div className='relative grid h-full w-full grid-cols-[minmax(0,1fr)] grid-rows-[auto_minmax(0,1fr)_auto] justify-items-center gap-1.5 lg:nophone:max-w-80'>
        <div className='relative grid w-fit max-w-full gap-1 rounded-lg border border-atlas-gold-muted bg-atlas-deep p-2 font-mono text-atlas-cream shadow-paper sm:p-2.5'>
          <p className='grid grid-flow-col items-center justify-between gap-4 text-2xs uppercase tracking-xl text-atlas-gold-muted max-sm:hidden'>
            <span>Arrivals</span>
            <PlaneArrow className='rotate-[20deg] text-poster-gold-light' />
          </p>
          {times.rows.map((row, i) => (
            <Flaps key={row} text={row} width={times.width} delay={0.3 + i * 0.2} />
          ))}
          <Flaps text={STATUS} width={times.width} delay={times.status} className='text-poster-gold-light' />
        </div>
        <div className='cl-pop grid h-full w-full min-h-0' style={{ '--pop-delay': `${times.outline}s` }}>
          <OutlineSvg outline={outline} code={code} />
        </div>
        <ModelRow models={models} start={times.outline + 0.3} scale={3.2} />
      </div>
    </>
  );
}

/* ---------- 5 Stamped in ---------- */

function PassportPicture({ code, outline, models }) {
  const stampId = useId();
  const [first, second] = cityStampsFor(code);
  return (
    <div className='relative grid h-full w-full grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)_auto] justify-items-center'>
      {/* The open passport: its two pages, the fold between them, its page numbers */}
      <div className='cl-jolt relative grid aspect-[3/2] h-full min-h-0 max-w-full -rotate-2 grid-cols-2 overflow-hidden rounded-md bg-poster-paper shadow-paper'>
        <span aria-hidden='true' className='pointer-events-none absolute inset-y-0 left-1/2 w-10 -translate-x-1/2 bg-linear-to-r from-transparent via-poster-ink/15 to-transparent' />
        <div className='relative grid place-items-center p-[10%]'>
          <div className='absolute inset-[14%] grid'>
            <OutlineSvg outline={outline} code={code} tone='watermark' />
          </div>
          <div className='cl-slam relative grid w-[82%]' style={{ '--slam-delay': '0.5s' }}>
            <EntryStamp countryCode={code} status='VISITED' enteredOn={null} />
          </div>
          <span className='absolute bottom-1.5 left-3 font-atlas text-[0.6rem] text-poster-ink/50'>12</span>
        </div>
        <div className='relative grid grid-rows-2 place-items-center p-[6%]'>
          {first ? (
            <span className='cl-slam grid w-[78%] -translate-x-2' style={{ '--slam-delay': '1s' }}>
              <CountryStamp id={`${stampId}-a`} stamp={first} ink='green' rotate={-8} className='w-full' />
            </span>
          ) : null}
          {second ? (
            <span className='cl-slam grid w-[72%] translate-x-3' style={{ '--slam-delay': '1.5s' }}>
              <CountryStamp id={`${stampId}-b`} stamp={second} ink='orange' rotate={10} className='w-full' />
            </span>
          ) : null}
          <span className='absolute bottom-1.5 right-3 font-atlas text-[0.6rem] text-poster-ink/50'>13</span>
        </div>
      </div>
      {/* Standing in front of the book's foot */}
      <ModelRow models={models} start={2.0} scale={3.4} className='-translate-y-5' />
    </div>
  );
}

/* ---------- 6 Fireworks ---------- */

const BURST = Array.from({ length: 14 }, (_, i) => (i * 360) / 14);

// Fireworks going up all round the screen, one after another, again and again
function FireworksStage() {
  return (
    <div aria-hidden='true' className='pointer-events-none absolute inset-0 overflow-hidden'>
      {FIREWORKS.map((firework) => (
        <span key={firework.id} className='absolute' style={{ left: `${firework.x}%`, top: `${firework.y}%`, '--fw-delay': `${firework.delay}ms` }}>
          <span className='cl-rocket absolute left-0 top-0 h-5 w-0.5 -translate-x-1/2 rounded-full bg-poster-gold-light' />
          <svg viewBox='-50 -50 100 100' className={`cl-firework absolute left-0 top-0 size-40 -translate-1/2 overflow-visible ${firework.ink}`} fill='none' strokeLinecap='round'>
            {BURST.map((angle) => (
              <g key={angle} transform={`rotate(${angle})`}>
                <line x1='0' y1='-12' x2='0' y2='-34' strokeWidth='2.4' />
                <circle cx='0' cy='-42' r='0.6' strokeWidth='3' />
                <line x1='0' y1='-8' x2='0' y2='-18' strokeWidth='1.6' transform={`rotate(${180 / BURST.length})`} />
              </g>
            ))}
          </svg>
        </span>
      ))}
    </div>
  );
}

function FireworksPicture({ code, outline, models }) {
  return (
    <div className={PICTURE_STACK}>
      <span aria-hidden='true' className='cl-fade-in absolute inset-0 bg-radial from-poster-gold-light/25 to-transparent to-70%' />
      <div className='cl-pop grid min-h-0' style={{ '--pop-delay': '0.2s' }}>
        <div className='cl-float grid h-full min-h-0'>
          <OutlineSvg outline={outline} code={code} />
        </div>
      </div>
      <ModelRow models={models} start={0.6} step={0.25} />
    </div>
  );
}

/* ---------- The screen ---------- */

const DESIGNS = {
  today: { Picture: TodayPicture },
  touchdown: { Picture: TouchdownPicture, slam: 2.5, pass: 'cl-pass-slide', passDelay: 0.3 },
  colourIn: { Picture: ColourInPicture, Stage: ConfettiStage, slam: 2.6, pass: 'cl-pass-rise' },
  world: { Picture: WorldPicture, slam: 2.75, pass: 'cl-pass-unfold' },
  board: { Picture: BoardPicture, slam: (name) => boardTimes(name).slam, pass: 'cl-pass-slide' },
  passport: { Picture: PassportPicture, slam: 2.1, pass: 'cl-pass-slide' },
  fireworks: { Picture: FireworksPicture, Stage: FireworksStage, slam: 1.2, pass: 'cl-pass-rise' },
};

// The boarding pass, as the map's (CelebrationPass), its entry stamp coming down after `slam`
// seconds (today's: its own time)
function LabPass({ code, name, titleId, textId, slam, onClose }) {
  const facts = [
    { key: 'destination', label: 'Destination', value: destinationWords(code, name) },
    { key: 'first', label: 'First went', value: 'Not dated yet' },
    { key: 'passport', label: 'Passport', value: 'A page of its own' },
  ];
  const stamp = (
    <div
      aria-hidden='true'
      className={`grid ${slam === undefined ? 'motion-safe:animate-stamp-slam' : 'cl-slam'}`}
      style={slam === undefined ? undefined : { '--slam-delay': `${slam}s` }}
    >
      <EntryStamp countryCode={code} status='VISITED' enteredOn={null} />
    </div>
  );
  return (
    <CelebrationPass
      label={passLabel('country')}
      kicker=''
      heading={countryCelebrationTitle(name, 'VISITED')}
      titleId={titleId}
      textId={textId}
      words={countryPassWords('VISITED')}
      facts={facts}
      stamp={stamp}
      onClose={onClose}
      buttons={
        <>
          <Button small quiet onClick={onClose}>
            Open passport
          </Button>
          <Button small onClick={onClose}>
            Carry on
          </Button>
        </>
      }
    />
  );
}

/** One celebration, `design` (utils/celebrationLab/celebrationLabOptions.js) for `code` */
function LabCelebration({ design, code, screen = false, dialogRef = undefined, onClose = NOTHING }) {
  const spec = DESIGNS[design] || DESIGNS.today;
  const name = countryName(code);
  const outline = useCountryOutline(code);
  const models = useMemo(() => modelsForPlace(code), [code]);
  const titleId = useId();
  const textId = useId();
  const { Picture, Stage } = spec;
  const slam = typeof spec.slam === 'function' ? spec.slam(name) : spec.slam;
  return (
    <>
      {Stage ? <Stage code={code} /> : null}
      <div
        ref={dialogRef}
        {...(screen ? { role: 'dialog', 'aria-modal': 'true', 'aria-labelledby': titleId, 'aria-describedby': textId } : {})}
        className={DIALOG_BOX}
        data-celebration-lab={design}
      >
        <div aria-hidden='true' inert className={PICTURE_BOX}>
          <Picture code={code} name={name} outline={outline} models={models} />
        </div>
        <div className={`grid max-h-full min-h-0 w-full ${spec.pass || ''}`} style={spec.passDelay ? { '--pass-delay': `${spec.passDelay}s` } : undefined}>
          <LabPass code={code} name={name} titleId={titleId} textId={textId} slam={slam} onClose={onClose} />
        </div>
      </div>
    </>
  );
}

// The map behind, dimmed as the celebration dims it: its sea, its land, the two scrims
function MapBehind() {
  return (
    <div aria-hidden='true' className='pointer-events-none absolute inset-0 bg-map-sea'>
      <span className='cl-world-mask cl-world-land absolute inset-x-0 top-1/2 aspect-[2000/840] -translate-y-1/2 bg-map-land' />
      <span className='absolute inset-0 bg-scrim' />
      <span className='absolute inset-0 bg-scrim' />
    </div>
  );
}

/**
 * Dev only (the celebration lab): one celebration in a frame on the page, over a dimmed map, as
 * the map would show it. `run` 0 shows the map alone; each new `run` (or country) plays it from
 * the start. Its buttons do nothing here.
 */
export function LabCelebrationFrame({ design, code, run }) {
  return (
    <div
      className='relative grid min-h-[46rem] grid-rows-[minmax(0,1fr)] place-items-center overflow-hidden rounded-xl border border-atlas-gold-muted px-4 py-6 lg:min-h-[42rem]'
      style={{ '--cl-fall': '50rem' }}
      data-celebration-lab-frame={design}
    >
      <MapBehind />
      {run ? (
        <div key={`${code}-${run}`} inert className='contents'>
          <LabCelebration design={design} code={code} />
        </div>
      ) : null}
    </div>
  );
}

/**
 * Dev only (the celebration lab): one celebration over the whole page, as the map opens it
 * (CelebrationDialog's frame); its close stamp, its buttons, Escape or a press outside close it.
 */
export function LabCelebrationScreen({ design, code, onClose }) {
  const dialogRef = useModalA11y(onClose);
  return (
    <div
      className='fixed inset-0 z-60 grid grid-rows-[minmax(0,1fr)] place-items-center overflow-hidden bg-scrim px-4 py-6 sideways:py-3 shortphone:py-3'
      style={{ '--cl-fall': '110vh' }}
      onMouseDown={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div aria-hidden='true' className='pointer-events-none absolute inset-0 bg-scrim' />
      <LabCelebration design={design} code={code} screen dialogRef={dialogRef} onClose={onClose} />
    </div>
  );
}
