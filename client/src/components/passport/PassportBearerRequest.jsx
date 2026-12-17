import React, { useId } from 'react';
// Components
import PassportCrest from './PassportCrest';

const round = (n) => Math.round(n * 10) / 10;

// The engraved band at the foot, drawn on a 320 × 44 grid: two ribbons of fine waves, each a
// bundle of lines with the same swing, their starts spread over half a turn, so they twist
// round each other like a banknote's guilloché; the second slower and shallower, behind
const BAND_W = 320;
const BAND_H = 44;
const ribbon = ({ lines, base, amp, length, shift = 0 }) =>
  Array.from({ length: lines }, (_, i) => {
    const phase = shift + (i / lines) * Math.PI;
    const points = [];
    for (let x = 0; x <= BAND_W; x += 4) points.push(`${x} ${round(base + amp * Math.sin((x / length) * 2 * Math.PI + phase))}`);
    return `M${points.join('L')}`;
  });
const FRONT = ribbon({ lines: 12, base: 22, amp: 13, length: 106 });
const BACK = ribbon({ lines: 10, base: 22, amp: 7, length: 64, shift: 1.2 });

// A flourish under the words: two fine curling strokes either side of a small star
const FLOURISH_STAR = Array.from({ length: 10 }, (_, i) => {
  const r = i % 2 ? 1.8 : 4.5;
  const deg = -90 + i * 36;
  return `${round(60 + r * Math.cos((deg * Math.PI) / 180))} ${round(8 + r * Math.sin((deg * Math.PI) / 180))}`;
}).join('L');

function EngravedBand() {
  const id = useId().replace(/[^a-zA-Z0-9_-]/g, '');
  return (
    <svg viewBox={`0 0 ${BAND_W} ${BAND_H}`} preserveAspectRatio='none' aria-hidden='true' focusable='false' className='block h-11 w-full text-colour9' data-security-waves=''>
      <defs>
        {/* Faded out at both ends, as the print runs off a real page */}
        <linearGradient id={`${id}-fade`} x1='0' x2='1' y1='0' y2='0'>
          <stop offset='0' stopColor='white' stopOpacity='0' />
          <stop offset='0.18' stopColor='white' stopOpacity='1' />
          <stop offset='0.82' stopColor='white' stopOpacity='1' />
          <stop offset='1' stopColor='white' stopOpacity='0' />
        </linearGradient>
        <mask id={`${id}-ends`}>
          <rect width={BAND_W} height={BAND_H} fill={`url(#${id}-fade)`} />
        </mask>
      </defs>
      <g mask={`url(#${id}-ends)`} fill='none' stroke='currentColor'>
        <g className='opacity-30'>
          {BACK.map((d) => (
            <path key={d} d={d} strokeWidth='0.5' vectorEffect='non-scaling-stroke' />
          ))}
        </g>
        <g className='opacity-60'>
          {FRONT.map((d) => (
            <path key={d} d={d} strokeWidth='0.6' vectorEffect='non-scaling-stroke' />
          ))}
        </g>
      </g>
    </svg>
  );
}

function Flourish() {
  return (
    <svg viewBox='0 0 120 16' aria-hidden='true' focusable='false' className='block h-4 w-28 text-colour9' data-flourish=''>
      <g fill='none' stroke='currentColor' strokeLinecap='round'>
        <path d='M53 8C42 8 33 4 22 6S8 11 3 8' strokeWidth='0.9' />
        <path d='M67 8C78 8 87 4 98 6S112 11 117 8' strokeWidth='0.9' />
      </g>
      <path d={`M${FLOURISH_STAR}Z`} fill='currentColor' />
    </svg>
  );
}

/**
 * The bearer's request (17 Dec 2026, the user's pick from the ideas for the passport's empty
 * page; then "make it look really good and in theme"): the printed page inside a passport's
 * front, in the passport page's own colours and lettering, never a new ink: the crest printed
 * in the labels' brown (colour9), "My Planet View" in the labels' lettering, the request in the
 * page's ink in italics, set line by line, the bearers' names in its weight for names (the
 * left-hand page's), a flourish, and an engraved band of fine brown waves along the foot,
 * level with the foot of the traveller's box beside it. On a wide screen's travellers' spread it
 * fills the right-hand page a single traveller leaves empty (PassportPhotoPage); the words are
 * utils/passport/bearerRequest.js'. The art is decoration; the words are read as one sentence.
 * It fits the room it's given, never more (the user: "it need to fit the page size so there is
 * no scroll bar"): PassportPhotoPage lays it over a slot as tall as the traveller's box, so it
 * never makes the spread taller, and the crest shrinks from 6rem to 2.5rem where that's short.
 */
function PassportBearerRequest({ lines, className = '' }) {
  return (
    <div className={`grid grid-rows-[minmax(0,1fr)_auto] gap-4 overflow-hidden text-center ${className}`} data-bearer-request=''>
      <div className='grid min-h-0 grid-rows-[minmax(2.5rem,6rem)_auto_auto] content-center justify-items-center gap-4 pt-2' data-bearer-top=''>
        <PassportCrest printed className='aspect-square h-full w-auto text-colour9' />
        <p className='grid max-w-[19rem] gap-0.5 italic leading-relaxed text-colour4' data-bearer-words=''>
          {lines.map((line, i) => (
            <React.Fragment key={i}>
              {i ? ' ' : null}
              <span
                className={
                  i ? 'block text-balance' : 'block pb-1 font-travel text-sm not-italic uppercase tracking-2xl text-colour9'
                }
              >
                {line.before}
                {line.names ? (
                  <span className='font-semibold' data-bearer-names=''>
                    {line.names}
                  </span>
                ) : null}
                {line.after ?? null}
              </span>
            </React.Fragment>
          ))}
        </p>
        <Flourish />
      </div>
      <EngravedBand />
    </div>
  );
}

export default PassportBearerRequest;
