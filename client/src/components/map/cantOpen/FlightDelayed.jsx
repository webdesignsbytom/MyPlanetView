import React from 'react';
import { Link } from 'react-router-dom';
// Constants
import { MAP_PAGE_URL } from '@/utils/constants/routes';
// Components
import LoadingVehicle from '@/components/map/LoadingVehicle';

// The departures board's rows: yours delayed between two others. `wide` columns only from sm.
const ROWS = [
  { time: '09:40', place: 'Paris', gate: 'A4', status: 'Departed' },
  { time: '10:15', place: 'Your map', gate: '--', status: 'Delayed', yours: true },
  { time: '10:30', place: 'Kyoto', gate: 'B7', status: 'On time' },
];
const WIDTHS = { time: 5, place: 8, gate: 2, status: 8 };
// Each of your row's letters flaps over this long after the one before it
const FLAP_STEP_MS = 70;

// One column of a row: a tile per letter, padded to the column's width. Your row's status
// flaps over letter by letter (`flap`, after `delay`). Screens under 375px wide get narrower
// tiles, and the board and card less padding, so the card fits a 320px phone
function Flaps({ text, width, flap = false, delay = 0, className = '' }) {
  const letters = text.toUpperCase().padEnd(width, ' ').split('');
  return (
    <span className={`grid grid-flow-col justify-start gap-0.5 ${className}`}>
      {letters.map((letter, i) => (
        <span
          // The tiles are positions on the board, so their place is their key
          key={i}
          className={`flap-tile grid h-6 w-3.5 place-items-center max-[374px]:w-3 text-xs sm:h-7 sm:w-4.5 sm:text-sm ${flap ? 'motion-safe:animate-flap-in' : ''}`}
          style={flap ? { '--flap-delay': `${delay + i * FLAP_STEP_MS}ms` } : undefined}
        >
          {letter === ' ' ? ' ' : letter}
        </span>
      ))}
    </span>
  );
}

// The board itself: decorative (the heading and words say it). As wide as its rows, so its
// padding is the same on every side (9 Dec 2026, the user's reports: the rows sat at the left,
// then, the board stretched to the card, far more room at their sides than above and below)
function DeparturesBoard() {
  return (
    <div aria-hidden='true' data-departures-board='' className='grid w-fit max-w-full rounded-lg border border-atlas-gold-muted bg-atlas-deep p-3 font-mono max-[374px]:p-2 sm:p-4'>
      <div data-board-rows='' className='grid gap-2'>
        <p className='grid grid-cols-[auto_1fr] items-center gap-2 text-left text-2xs font-bold uppercase tracking-xl text-atlas-gold'>
          <LoadingVehicle kind='plane' className='h-3 w-7 text-atlas-gold' />
          Departures
        </p>
        {ROWS.map((row) => (
          <div key={row.place} data-board-row={row.yours ? 'yours' : ''} className={`grid grid-flow-col justify-start gap-4 max-[374px]:gap-3 sm:gap-3 ${row.yours ? 'text-atlas-cream' : 'text-atlas-muted'}`}>
            <Flaps text={row.time} width={WIDTHS.time} className='hidden sm:grid' />
            <Flaps text={row.place} width={WIDTHS.place} />
            <Flaps text={row.gate} width={WIDTHS.gate} className='hidden sm:grid' />
            <Flaps text={row.status} width={WIDTHS.status} flap={row.yours} delay={600} className={row.yours ? 'text-atlas-gold-bright' : ''} />
          </div>
        ))}
      </div>
    </div>
  );
}

/**
 * The map can't be opened because the server didn't answer: it's down, or there's no
 * connection (the reason 'offline', utils/map/mapErrorReason.js; 9 Dec 2026, the user's wish: a
 * look for each reason): an airport's departures board with your map's flight flapping over to
 * "Delayed" under the heading, "Try again" (the page again) and the way to your own map
 * (`ownMapLink`, as the plain card's). The plane circling a pin over the heading went the same
 * day (the user's wish). The card is as wide as the board and its own padding (the screen's
 * width at most): a card of a set width either left the board sticking out on the right (36rem,
 * too narrow for its tiles from sm) or room to spare round it (the user's reports)
 */
export default function FlightDelayed({ ownMapLink = false }) {
  return (
    <div data-cant-open='offline' className='atlas-card grid w-fit max-w-full justify-items-center gap-5 px-5 py-8 text-center max-[374px]:px-3 sm:px-8'>
      <div className='grid gap-2'>
        <h1 className='text-4xl font-bold uppercase tracking-wider text-atlas-title'>Flight delayed</h1>
        <span aria-hidden='true' className='atlas-rule h-0.5 w-full' />
        <p>We couldn’t reach the server.</p>
        <p className='text-atlas-muted'>Check your connection, then try again.</p>
      </div>
      <DeparturesBoard />
      <div className='grid gap-3 sm:grid-flow-col'>
        <button type='button' className='btn-atlas' onClick={() => window.location.reload()}>
          Try again
        </button>
        {ownMapLink ? (
          <Link to={MAP_PAGE_URL} className='btn-paper'>
            Go to your own map
          </Link>
        ) : null}
      </div>
    </div>
  );
}
