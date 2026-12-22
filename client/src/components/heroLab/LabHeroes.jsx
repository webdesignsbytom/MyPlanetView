import React, { useMemo } from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaArrowRight, FaCamera, FaPlane } from 'react-icons/fa';
// Styles: the tickets
import '@/styles/stubTicket.css';
// Components
import CountryStamp from '@/components/common/CountryStamp';
import Postmark from '@/components/common/Postmark';
import PassportCrest from '@/components/passport/PassportCrest';
// Utils
import { SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
import { HOME_PLACES } from '@/utils/home/destinations';
import { COUNTRY_SHAPES } from '@/utils/map/countryShapes';
import { projectToMap } from '@/utils/map/projection';
import { pastelFill } from '@/utils/map/visitStatus';
import { WORLD_VIEW_BOX, worldByPastel } from '@/utils/trips/planTripWorld';
import { HERO_WORDS } from '@/utils/heroLab/heroOptions';

// The home page's own travel photos (utils/home/destinations.js), by their place's number
const PHOTO = Object.fromEntries(HOME_PLACES.map((p) => [p.id, p]));
const photo = (id) => PHOTO[id]?.image;
const W = HERO_WORDS;

// The world picture's box (WORLD_VIEW_BOX: x 0 to 2000, y 10 to 850): a place's spot as a share of it
const VIEW = { x: 0, y: 10, w: 2000, h: 840 };
function spotOf(lon, lat) {
  const { x, y } = projectToMap(lat, lon);
  return { x, y, left: `${((x - VIEW.x) / VIEW.w) * 100}%`, top: `${((y - VIEW.y) / VIEW.h) * 100}%` };
}

/** The two buttons: the main one to sign up, the quiet one under or beside it. */
function Buttons({ className = '' }) {
  return (
    <div className={`grid gap-3 sm:grid-flow-col sm:justify-start ${className}`}>
      <Link to={SIGN_UP_PAGE_URL} className='btn-atlas grid grid-flow-col items-center justify-center gap-2 whitespace-nowrap [--btn-size:1.15rem]'>
        {W.cta}
        <FaArrowRight aria-hidden='true' className='text-sm' />
      </Link>
      <Link to={SIGN_UP_PAGE_URL} className='btn-paper grid place-items-center whitespace-nowrap [--btn-size:1.15rem]'>
        {W.second}
      </Link>
    </div>
  );
}

/** A photo as a print in its white frame, tilted by `tilt` (a rotate class). */
function Print({ id, className = '', tilt = '', alt = '' }) {
  return (
    <span className={`grid border-[6px] border-photo-white bg-photo-white shadow-paper ${tilt} ${className}`}>
      <img src={photo(id)} alt={alt} loading='lazy' className='aspect-[4/3] w-full object-cover' />
    </span>
  );
}

// ---- 1. The map is the hero --------------------------------------------------------------------

const BEEN_TO = ['FR', 'IT', 'ES', 'PT', 'GB', 'IS', 'MA', 'EG', 'JP', 'TH', 'PE', 'US', 'AU', 'NZ', 'ZA', 'MX', 'IN', 'CL', 'ID'];
// Pinned photos, in the order the string runs, clear of the words' card over the Americas:
// Mont Saint-Michel, Giza, the Hawa Mahal, Railay, Fuji and the place in Australia
const PINNED = ['250', '818', '356', '764', '392', '036'];

function MapHero({ headingId }) {
  const land = useMemo(() => worldByPastel(), []);
  const lit = useMemo(() => BEEN_TO.map((code) => (COUNTRY_SHAPES[code] || []).join(' ')).join(' '), []);
  const pins = PINNED.map((id) => ({ id, ...spotOf(...PHOTO[id].point) }));
  return (
    <section aria-labelledby={headingId} className='relative grid grid-cols-[minmax(0,1fr)] overflow-hidden rounded-2xl bg-(--atlas-night) text-atlas-cream'>
      {/* On a phone the map is drawn bigger than the screen, Europe to Australia in view */}
      <div className='grid overflow-hidden'>
      <div className='relative aspect-[2000/840] w-full max-lg:w-[170%] max-lg:-ml-[66%]'>
        <svg viewBox={WORLD_VIEW_BOX} aria-hidden='true' className='absolute inset-0 h-full w-full'>
          {land.map(({ pastel, d }) => (
            <path key={pastel} d={d} className={`${pastelFill(pastel)} opacity-25`} />
          ))}
          <path d={lit} className='fill-(--atlas-gold) opacity-90' />
          {/* The red string from pin to pin, hanging a little, as on a corkboard */}
          {pins.slice(1).map((pin, i) => {
            const from = pins[i];
            const mx = (from.x + pin.x) / 2;
            const my = (from.y + pin.y) / 2 + Math.abs(pin.x - from.x) * 0.12;
            return <path key={pin.id} d={`M${from.x} ${from.y} Q${mx} ${my} ${pin.x} ${pin.y}`} fill='none' className='stroke-(--atlas-red-top)' strokeWidth='3' />;
          })}
          {pins.map((pin) => (
            <circle key={pin.id} cx={pin.x} cy={pin.y} r='7' className='fill-(--atlas-red-top) stroke-(--atlas-cream)' strokeWidth='2' />
          ))}
        </svg>
        {pins.map((pin, i) => (
          <span key={pin.id} className='absolute w-[9%] -translate-x-1/2 -translate-y-[112%]' style={{ left: pin.left, top: pin.top }}>
            <Print id={pin.id} tilt={i % 2 ? 'rotate-3' : '-rotate-3'} className='border-4' />
          </span>
        ))}
      </div>
      </div>
      {/* The words: over the map's corner on a wide screen, under it on a phone */}
      <div className='grid gap-4 p-6 lg:absolute lg:bottom-8 lg:left-8 lg:max-w-lg lg:rounded-xl lg:border lg:border-atlas-gold-muted lg:bg-(--atlas-night)/90 lg:p-7 lg:shadow-paper'>
        <p className='justify-self-start bg-(--atlas-red-top) px-3 py-1 text-xs font-bold uppercase tracking-xl text-atlas-gold'>My Planet View</p>
        <h2 id={headingId} className='font-atlas text-3xl font-bold leading-tight text-atlas-title sm:text-4xl'>
          {W.title}
        </h2>
        <p className='text-atlas-cream/90'>{W.lede}</p>
        <Buttons />
      </div>
    </section>
  );
}

// ---- 2. An open passport -----------------------------------------------------------------------

const STAMPS = ['JP', 'MA', 'IT', 'PE', 'IS', 'TH', 'FR', 'EG', 'AU'];
const STAMP_INKS = ['deep', 'green', 'orange'];
const STAMP_TILTS = [-12, 8, -4, 14, -9, 5, -15, 10, -6];
// A passport page: cream, navy words, its fine engraved lines
const PAGE = 'relative grid content-start gap-4 bg-(--atlas-paper) p-6 text-(--atlas-deep) sm:p-8';

function PassportHero({ headingId }) {
  return (
    <section aria-labelledby={headingId} className='atlas-leather grid place-items-center rounded-2xl bg-(--atlas-night) px-4 py-12 sm:px-10 sm:py-16'>
      {/* The cover's burgundy round the two pages, the fold down the middle */}
      <div className='grid w-full max-w-5xl rounded-2xl bg-(--atlas-red-deep) p-2.5 shadow-paper sm:p-3.5'>
        <div className='grid overflow-hidden rounded-xl lg:grid-cols-2'>
          <div className={`${PAGE} lg:shadow-[inset_-24px_0_30px_-24px_var(--atlas-shadow)]`}>
            <div className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3'>
              <PassportCrest printed className='size-14 text-(--atlas-gold-muted)' />
              <p className='text-xs font-bold uppercase tracking-xl text-(--atlas-gold-muted)'>Passport · Passeport · Pasaporte</p>
            </div>
            <dl className='grid grid-cols-2 gap-x-4 gap-y-1 text-sm'>
              {[
                ['Holder', 'You'],
                ['Destinations', 'Everywhere'],
                ['Photos', 'Every one'],
                ['Shared with', 'Only who you choose'],
              ].map(([label, value]) => (
                <div key={label} className='grid border-b border-dashed border-(--atlas-gold-muted) pb-1'>
                  <dt className='text-2xs uppercase tracking-xl opacity-70'>{label}</dt>
                  <dd className='font-semibold'>{value}</dd>
                </div>
              ))}
            </dl>
            <h2 id={headingId} className='font-atlas text-3xl font-bold leading-tight sm:text-4xl'>
              {W.title}
            </h2>
            <p>{W.lede}</p>
            <Buttons />
            <p aria-hidden='true' className='overflow-hidden whitespace-nowrap font-mono text-sm tracking-widest opacity-60'>
              P&lt;WORLD&lt;&lt;YOUR&lt;&lt;TRAVELS&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;&lt;
            </p>
          </div>
          <div className={`${PAGE} lg:shadow-[inset_24px_0_30px_-24px_var(--atlas-shadow)]`}>
            <p className='text-xs font-bold uppercase tracking-xl text-(--atlas-gold-muted)'>Visas · Entries</p>
            <div aria-hidden='true' className='grid grid-cols-3 gap-2'>
              {STAMPS.map((code, i) => (
                <CountryStamp
                  key={code}
                  id={`hero-passport-${code}`}
                  code={code}
                  rotate={STAMP_TILTS[i]}
                  ink={STAMP_INKS[i % STAMP_INKS.length]}
                  className='w-full motion-safe:animate-stamp-slam'
                  style={{ animationDelay: `${300 + i * 220}ms` }}
                />
              ))}
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

// ---- 3. One giant boarding pass ----------------------------------------------------------------

const PASS_LABEL = 'text-2xs uppercase tracking-xl text-atlas-gold-muted';
// A punched notch where the stub's perforation meets the ticket's edge
const PASS_NOTCH = 'absolute z-10 size-8 rounded-full border border-atlas-gold-muted bg-(--atlas-ground)';

function PassHero({ headingId }) {
  return (
    <section aria-labelledby={headingId} className='relative grid place-items-center overflow-hidden rounded-2xl px-3 py-12 sm:px-8 sm:py-16'>
      {/* Dashed flight paths across the paper behind it */}
      <svg aria-hidden='true' viewBox='0 0 1000 400' preserveAspectRatio='none' className='absolute inset-0 h-full w-full text-ground-gold opacity-40'>
        <path d='M-20 330 Q 300 40 620 160 T 1020 60' fill='none' stroke='currentColor' strokeWidth='2' strokeDasharray='8 10' />
        <path d='M-20 120 Q 400 380 760 260 T 1020 320' fill='none' stroke='currentColor' strokeWidth='2' strokeDasharray='8 10' />
      </svg>
      <div className='stub-ticket relative grid w-full max-w-6xl overflow-hidden lg:grid-cols-[minmax(0,1fr)_17rem]'>
        <div className='grid gap-6 p-6 sm:p-10'>
          <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-4'>
            <p className={PASS_LABEL}>Boarding pass · My Planet View · Economy</p>
            <span aria-hidden='true' className='atlas-barcode hidden h-6 w-24 sm:block' />
          </div>
          {/* From your camera roll to your own world map */}
          <div aria-hidden='true' className='grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-4'>
            <div className='grid'>
              <span className='font-atlas text-5xl font-bold tracking-wide text-atlas-title sm:text-7xl'>CAM</span>
              <span className='text-sm'>Your camera roll</span>
            </div>
            <span className='grid grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] items-center gap-2 text-atlas-gold'>
              <span className='h-0 border-t-2 border-dashed border-atlas-gold-muted' />
              <FaPlane className='text-2xl' />
              <span className='h-0 border-t-2 border-dashed border-atlas-gold-muted' />
            </span>
            <div className='grid text-right'>
              <span className='font-atlas text-5xl font-bold tracking-wide text-atlas-title sm:text-7xl'>MAP</span>
              <span className='text-sm'>Your own world map</span>
            </div>
          </div>
          <h2 id={headingId} className='font-atlas text-3xl font-bold leading-tight sm:text-5xl'>
            {W.title}
          </h2>
          <p className='max-w-2xl text-lg'>{W.lede}</p>
          <dl className='grid grid-cols-2 gap-3 sm:grid-cols-4'>
            {[
              ['Passenger', 'You'],
              ['Class', 'Free to start'],
              ['Gate', 'No app needed'],
              ['Seat', 'Window, always'],
            ].map(([label, value]) => (
              <div key={label} className='grid rounded-md border border-dashed border-atlas-gold-muted px-3 py-2'>
                <dt className={PASS_LABEL}>{label}</dt>
                <dd className='font-semibold'>{value}</dd>
              </div>
            ))}
          </dl>
        </div>
        {/* The stub: behind a dashed perforation, punched where it meets the edges */}
        <div className='relative grid content-center justify-items-center gap-5 border-t border-dashed border-atlas-gold-muted p-6 text-center lg:border-l lg:border-t-0'>
          <span aria-hidden='true' className={`${PASS_NOTCH} -left-4 -top-4 lg:-left-4 lg:-top-4`} />
          <span aria-hidden='true' className={`${PASS_NOTCH} -right-4 -top-4 lg:-bottom-4 lg:-left-4 lg:right-auto lg:top-auto`} />
          <p className={PASS_LABEL}>Admit one</p>
          <p className='font-atlas text-6xl font-bold text-atlas-gold'>1A</p>
          <span aria-hidden='true' className='grid size-24 -rotate-12 place-content-center rounded-full border-4 border-double border-atlas-gold text-center text-xs font-bold uppercase leading-tight tracking-wider text-atlas-gold'>
            Private
            <br />
            until shared
          </span>
          <Link to={SIGN_UP_PAGE_URL} className='btn-atlas grid w-full place-items-center [--btn-size:1.15rem]'>
            Board now
          </Link>
        </div>
      </div>
    </section>
  );
}

// ---- 4. Departures board -----------------------------------------------------------------------

const BOARD_ROWS = [
  { time: '06:15', place: 'Mont St Michel', photos: '142', status: 'On your map' },
  { time: '07:40', place: 'Machu Picchu', photos: '88', status: 'On your map' },
  { time: '09:05', place: 'Mount Fuji', photos: '216', status: 'Boarding' },
  { time: '10:30', place: 'Railay Beach', photos: '64', status: 'On your map' },
  { time: '11:55', place: 'Giza Plateau', photos: '37', status: 'Stamped' },
  { time: '13:20', place: 'Anywhere next', photos: '--', status: 'Your call' },
];

// One cell of the board: a tile per letter, padded to `width`, flapping in after `delay`
function BoardFlaps({ text, width, delay = 0, className = '' }) {
  const letters = text.toUpperCase().padEnd(width, ' ').slice(0, width).split('');
  return (
    <span className={`grid grid-flow-col justify-start gap-0.5 ${className}`}>
      {letters.map((letter, i) => (
        <span
          // The tiles are places on the board, so their place is their key
          key={i}
          className='flap-tile grid h-7 w-4 place-items-center text-sm motion-safe:animate-flap-in sm:h-9 sm:w-5.5 sm:text-lg'
          style={{ '--flap-delay': `${delay + i * 45}ms` }}
        >
          {letter === ' ' ? ' ' : letter}
        </span>
      ))}
    </span>
  );
}

function BoardHero({ headingId }) {
  return (
    <section aria-labelledby={headingId} className='grid gap-8 rounded-2xl bg-(--atlas-night) px-4 py-10 text-atlas-cream sm:px-10 sm:py-14'>
      <div className='grid gap-3 text-center'>
        <p className='text-xs font-bold uppercase tracking-xl text-atlas-gold-muted'>My Planet View · Now boarding</p>
        <h2 id={headingId} className='font-atlas text-4xl font-bold uppercase leading-tight tracking-wide text-atlas-gold sm:text-6xl'>
          {W.short}
        </h2>
      </div>
      <div aria-hidden='true' className='grid w-fit max-w-full gap-2 justify-self-center overflow-x-auto rounded-xl border border-atlas-gold-muted bg-(--atlas-deep) p-4 font-mono sm:p-6'>
        <p className='grid grid-cols-[auto_1fr_auto] items-center gap-3 text-xs font-bold uppercase tracking-xl text-atlas-gold'>
          <FaPlane />
          Departures
          <span>Photos · Status</span>
        </p>
        {BOARD_ROWS.map((row, r) => (
          <div key={row.place} className={`grid grid-flow-col justify-start gap-3 sm:gap-5 ${r === 2 ? 'text-atlas-gold-bright' : 'text-atlas-cream'}`}>
            <BoardFlaps text={row.time} width={5} delay={r * 120} className='hidden md:grid' />
            <BoardFlaps text={row.place} width={14} delay={r * 120} />
            <BoardFlaps text={row.photos} width={3} delay={r * 120 + 400} className='hidden sm:grid' />
            <BoardFlaps text={row.status} width={11} delay={r * 120 + 600} className={row.status === 'Your call' ? 'text-atlas-gold-bright' : ''} />
          </div>
        ))}
      </div>
      <div className='grid justify-items-center gap-5 text-center'>
        <p className='max-w-2xl text-lg'>{W.lede}</p>
        <Buttons />
      </div>
    </section>
  );
}

// ---- 5. Camera roll to map ---------------------------------------------------------------------

// The heap: each photo's place in the pile (left and top as shares, width, tilt), set by hand
const HEAP = [
  ['250', 2, 4, 34, -8],
  ['804', 38, 0, 30, 6],
  ['818', 64, 8, 34, -4],
  ['512', 10, 30, 30, 10],
  ['356', 44, 26, 32, -12],
  ['764', 70, 34, 28, 7],
  ['360', 0, 58, 32, 5],
  ['410', 30, 54, 34, -6],
  ['392', 62, 62, 34, 12],
  ['840', 18, 74, 30, -10],
  ['604', 48, 78, 30, 4],
];
const SORTED = ['250', '818', '356', '764', '392', '604', '840', '036'];

function RollHero({ headingId }) {
  const land = useMemo(() => worldByPastel(), []);
  return (
    <section aria-labelledby={headingId} className='grid gap-10 rounded-2xl px-2 py-10 sm:px-6 sm:py-14'>
      <div className='grid justify-items-center gap-4 text-center'>
        <h2 id={headingId} className='max-w-4xl font-atlas text-4xl font-bold leading-tight text-ground-title sm:text-6xl'>
          Your camera roll, finally sorted by where you were.
        </h2>
        <p className='max-w-2xl text-lg'>{W.lede}</p>
        <Buttons />
      </div>
      <div aria-hidden='true' className='grid items-center gap-6 lg:grid-cols-[minmax(0,1fr)_auto_minmax(0,1.2fr)]'>
        <div className='grid gap-3'>
          <p className='grid grid-flow-col items-center justify-start gap-2 text-sm font-bold uppercase tracking-xl text-ground-muted'>
            <FaCamera /> Before: 4,812 photos
          </p>
          <div className='relative aspect-[5/4] w-full'>
            {HEAP.map(([id, left, top, width, tilt]) => (
              <span key={id} className='absolute' style={{ left: `${left}%`, top: `${top}%`, width: `${width}%`, transform: `rotate(${tilt}deg)` }}>
                <Print id={id} className='border-4' />
              </span>
            ))}
          </div>
        </div>
        <FaArrowRight className='justify-self-center text-5xl text-ground-gold max-lg:rotate-90' />
        <div className='grid gap-3'>
          <p className='text-sm font-bold uppercase tracking-xl text-ground-muted'>After: one map</p>
          <div className='relative aspect-[2000/840] w-full overflow-visible rounded-xl bg-(--atlas-night) shadow-paper'>
            <svg viewBox={WORLD_VIEW_BOX} className='absolute inset-0 h-full w-full'>
              {land.map(({ pastel, d }) => (
                <path key={pastel} d={d} className={pastelFill(pastel)} />
              ))}
            </svg>
            {SORTED.map((id, i) => {
              const spot = spotOf(...PHOTO[id].point);
              return (
                <span key={id} className='absolute w-[11%] -translate-x-1/2 -translate-y-full' style={{ left: spot.left, top: spot.top }}>
                  <Print id={id} tilt={i % 2 ? 'rotate-2' : '-rotate-2'} className='border-[3px]' />
                </span>
              );
            })}
          </div>
        </div>
      </div>
    </section>
  );
}

// ---- 6. Words full of photos -------------------------------------------------------------------

// A word cut out of a photo: the photo shows only through its letters, an outline and a burgundy
// shadow round them, as a vintage "Greetings from" postcard's
function PhotoWord({ word, id, position = 'center' }) {
  return (
    <span
      className='block bg-cover bg-clip-text text-transparent [-webkit-text-stroke:2px_var(--atlas-cream)]'
      style={{
        backgroundImage: `url(${photo(id)})`,
        backgroundPosition: position,
        fontFamily: 'Poppins, sans-serif',
        fontWeight: 700,
        filter: 'drop-shadow(6px 6px 0 var(--atlas-red-top)) drop-shadow(2px 2px 0 var(--atlas-deep))',
      }}
    >
      {word}
    </span>
  );
}

function LettersHero({ headingId }) {
  return (
    <section aria-labelledby={headingId} className='grid place-items-center rounded-2xl bg-(--atlas-night) px-3 py-10 sm:px-8 sm:py-14'>
      <div className='relative grid w-full max-w-6xl justify-items-center gap-6 overflow-hidden rounded-lg border-[10px] border-photo-white bg-(--atlas-paper) px-4 pb-10 pt-8 text-center text-(--atlas-deep) shadow-paper sm:px-10'>
        <p className='relative z-10 -rotate-3 bg-(--atlas-red-top) px-6 py-2 font-atlas text-2xl font-bold italic text-atlas-gold shadow-paper sm:text-4xl'>
          Greetings from
        </p>
        <h2 id={headingId} className='grid leading-[0.9]'>
          <span className='sr-only'>{W.title}</span>
          <span aria-hidden='true' className='grid text-[clamp(4.5rem,17vw,14rem)] uppercase'>
            <PhotoWord word='Your' id='392' position='center 30%' />
            <PhotoWord word='World' id='764' position='center 60%' />
          </span>
        </h2>
        <p className='max-w-xl font-atlas text-xl italic'>{W.short}</p>
        <p className='max-w-2xl'>{W.lede}</p>
        <Buttons className='justify-center!' />
        <CountryStamp id='hero-letters-stamp' code='FR' rotate={-14} ink='deep' className='absolute bottom-4 right-4 hidden w-36 sm:block' />
        <Postmark id='hero-letters-postmark' top='Par avion' bottom='My Planet View' className='postmark-red absolute left-4 top-4 hidden w-28 -rotate-12 sm:block' />
      </div>
    </section>
  );
}

// ---- 7. Scrapbook spread -----------------------------------------------------------------------

// Brown card, a shade darker at its edges
const KRAFT = {
  backgroundColor: 'color-mix(in srgb, var(--atlas-gold-muted) 45%, var(--atlas-paper))',
  backgroundImage: 'radial-gradient(ellipse at center, transparent 55%, color-mix(in srgb, var(--atlas-gold-muted) 35%, transparent))',
};
// A strip of label tape: navy, its letters pressed out in cream
const TAPE = 'justify-self-start bg-(--atlas-deep) px-4 py-2 font-mono text-xl font-bold uppercase tracking-[0.2em] text-atlas-cream shadow-paper sm:text-3xl';
// A piece of see-through sticky tape holding a photo's corner
const STICKY = 'absolute h-6 w-20 bg-(--atlas-cream)/60 shadow-sm';

function TapedPhoto({ id, caption, tilt, className = '' }) {
  return (
    <figure className={`relative grid gap-2 ${tilt} ${className}`}>
      <span aria-hidden='true' className={`${STICKY} -top-3 left-1/2 -translate-x-1/2 rotate-3`} />
      <Print id={id} />
      <figcaption className='font-signature text-lg text-(--atlas-deep)'>{caption}</figcaption>
    </figure>
  );
}

function ScrapbookHero({ headingId }) {
  return (
    <section aria-labelledby={headingId} className='grid gap-10 rounded-2xl px-5 py-12 shadow-paper sm:px-10 lg:grid-cols-[minmax(0,1fr)_minmax(0,1.15fr)] lg:items-center' style={KRAFT}>
      <div className='grid gap-4 text-(--atlas-deep)'>
        <h2 id={headingId} className='grid gap-3'>
          <span className={`${TAPE} -rotate-2`}>Your travel</span>
          <span className={`${TAPE} rotate-1`}>photo album</span>
          <span className={`${TAPE} -rotate-1`}>on your own map</span>
        </h2>
        {/* The words on a lined note, pinned on */}
        <div
          className='relative grid gap-3 rotate-1 bg-(--atlas-paper) px-6 pb-6 pt-7 shadow-paper'
          style={{ backgroundImage: 'repeating-linear-gradient(transparent 0 1.7rem, color-mix(in srgb, var(--atlas-info) 30%, transparent) 1.7rem calc(1.7rem + 1px))' }}
        >
          <span aria-hidden='true' className='absolute left-1/2 top-2 size-4 -translate-x-1/2 rounded-full bg-(--atlas-red-top) shadow-sm' />
          <p className='font-signature text-xl leading-[1.7rem]'>{W.lede}</p>
        </div>
        <Buttons />
      </div>
      <div aria-hidden='true' className='relative grid grid-cols-2 gap-x-6 gap-y-8 p-2'>
        <TapedPhoto id='250' caption='Mont Saint-Michel, at low tide' tilt='-rotate-3' />
        <TapedPhoto id='604' caption='Machu Picchu, worth every step' tilt='rotate-2' className='translate-y-6' />
        <TapedPhoto id='392' caption='Fuji from the train!' tilt='rotate-3' />
        <TapedPhoto id='764' caption='Railay. Never leaving.' tilt='-rotate-2' className='translate-y-4' />
        <span className='stub-ticket absolute -right-4 top-[60%] grid w-40 rotate-6 gap-1 px-4 py-3 text-center'>
          <span className='text-2xs uppercase tracking-xl text-atlas-gold-muted'>Admit one</span>
          <span className='font-atlas text-lg font-bold text-atlas-gold'>Giza Plateau</span>
          <span className='atlas-barcode h-4 w-full' />
        </span>
        <CountryStamp id='hero-scrapbook-stamp' code='PE' rotate={12} ink='green' className='absolute -bottom-8 left-1/3 w-32' />
      </div>
    </section>
  );
}

// ---- 8. Travel magazine cover ------------------------------------------------------------------

const COVER_LINES = ['1,366 landmarks to collect', 'Every photo, where you took it', 'Private until you share it', 'Stamps, badges and a passport'];

function CoverHero({ headingId }) {
  return (
    <section aria-labelledby={headingId} className='relative grid min-h-[44rem] overflow-hidden rounded-2xl text-atlas-cream'>
      <img src={photo('604')} alt='' className='absolute inset-0 h-full w-full object-cover' />
      <span aria-hidden='true' className='absolute inset-0 bg-linear-to-r from-(--atlas-night)/85 via-(--atlas-night)/40 to-transparent' />
      <span aria-hidden='true' className='absolute inset-x-0 top-0 h-48 bg-linear-to-b from-(--atlas-night)/70 to-transparent' />
      <div className='relative grid grid-rows-[auto_minmax(0,1fr)_auto] gap-6 p-6 sm:p-10'>
        <div className='grid gap-1'>
          <p className='text-xs font-bold uppercase tracking-xl text-atlas-gold'>The travel photo album issue · Free</p>
          {/* The masthead: the site's name across the top, as a magazine's */}
          <p aria-hidden='true' className='font-atlas text-[clamp(3rem,10vw,8.5rem)] font-bold uppercase leading-[0.85] tracking-tight'>
            My Planet View
          </p>
        </div>
        <div className='grid max-w-md content-center gap-5'>
          <h2 id={headingId} className='font-atlas text-4xl font-bold leading-tight sm:text-5xl'>
            Your world, on your own map
          </h2>
          <ul className='grid gap-3'>
            {COVER_LINES.map((line) => (
              <li key={line} className='border-l-4 border-(--atlas-red-top) pl-3 text-lg font-semibold'>
                {line}
              </li>
            ))}
          </ul>
        </div>
        <div className='grid items-end gap-6 sm:grid-cols-[minmax(0,1fr)_auto]'>
          <Buttons />
          <span aria-hidden='true' className='hidden w-36 gap-1 justify-self-end bg-photo-white p-2 sm:grid'>
            <span className='h-12 bg-[repeating-linear-gradient(90deg,var(--atlas-deep)_0_2px,transparent_2px_4px,var(--atlas-deep)_4px_7px,transparent_7px_9px)]' />
            <span className='text-center font-mono text-2xs tracking-widest text-(--atlas-deep)'>9 771234 567003</span>
          </span>
        </div>
      </div>
      {/* The sticker on the cover */}
      <span
        aria-hidden='true'
        className='absolute right-6 top-48 grid size-32 rotate-12 place-content-center rounded-full border-4 border-double border-atlas-gold bg-(--atlas-red-top) text-center font-atlas text-xl font-bold uppercase leading-tight text-atlas-gold shadow-paper sm:right-12 sm:top-56 sm:size-40 sm:text-2xl'
      >
        Free to
        <br />
        start
      </span>
      <p className='absolute bottom-2 right-4 text-2xs text-atlas-cream/80'>Photo: Machu Picchu, {PHOTO['604'].credit.author}</p>
    </section>
  );
}

// The eight heroes, by their design's id (utils/heroLab/heroOptions.js HERO_DESIGNS)
const LAB_HEROES = {
  map: MapHero,
  passport: PassportHero,
  pass: PassHero,
  board: BoardHero,
  roll: RollHero,
  letters: LettersHero,
  scrapbook: ScrapbookHero,
  cover: CoverHero,
};

/** Dev only (the hero lab): one of the home page's top's designs, `design` its id; its heading `headingId`. */
export default function LabHero({ design, headingId }) {
  const Hero = LAB_HEROES[design] || MapHero;
  return <Hero headingId={headingId} />;
}
