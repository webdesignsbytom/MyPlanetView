import React from 'react';
// Styles: the lab's animations
import '@/styles/celebrationLab.css';
// Components
import OneShotPicture from '@/components/oneShots/OneShotPicture';

// The One Shot's print, as the map's (CelebrationDialog), without its own way in
const PRINT = 'relative grid w-60 max-w-full bg-photo-white p-2 shadow-paper shortphone:w-52 lg:nophone:w-72';
const PHOTO = 'aspect-[4/3] w-full';
// The picture's one cell, the print in its middle
const STAGE = 'relative grid h-full w-full grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] place-items-center';
// A viewfinder's corner, by where it sits
const CORNERS = [
  'left-0 top-0 border-l-[3px] border-t-[3px]',
  'right-0 top-0 border-r-[3px] border-t-[3px]',
  'bottom-0 left-0 border-b-[3px] border-l-[3px]',
  'bottom-0 right-0 border-b-[3px] border-r-[3px]',
];
// A four-pointed sparkle
const SPARKLE = 'M12 0C13 8 16 11 24 12C16 13 13 16 12 24C11 16 8 13 0 12C8 11 11 8 12 0Z';

/* 6 Viewfinder: the camera's frame closes in on it and it comes into focus, the shutter's white
   flash, and it's a print, tilting as it's taken */
function Viewfinder({ photo }) {
  return (
    <div className={STAGE}>
      <span className={`${PRINT} cl-vf-print`}>
        <span className='relative grid overflow-hidden'>
          <OneShotPicture photo={photo} className={`cl-vf-focus ${PHOTO}`} />
          <span className='cl-vf-flash pointer-events-none absolute inset-0 bg-photo-white' />
        </span>
        <span className='cl-vf-frame pointer-events-none absolute -inset-4'>
          {CORNERS.map((corner) => (
            <span key={corner} className={`absolute size-8 border-poster-gold-light ${corner}`} />
          ))}
        </span>
      </span>
    </div>
  );
}

/* 7 Taped in: the print drops in and develops, then two strips of tape press it into the album */
function TapedIn({ photo }) {
  return (
    <div className={STAGE}>
      <span className={`${PRINT} celebration-print-drop -rotate-2`}>
        <OneShotPicture photo={photo} className={`celebration-develop ${PHOTO}`} />
        <span className='cl-tape absolute -left-6 -top-1 grid -rotate-[32deg]' style={{ '--tape-delay': '0.85s' }}>
          <span className='cl-tape-strip block h-7 w-20 bg-poster-cream/85 shadow-sm' />
        </span>
        <span className='cl-tape absolute -right-6 -top-1 grid rotate-[32deg]' style={{ '--tape-delay': '1s' }}>
          <span className='cl-tape-strip block h-7 w-20 bg-poster-cream/85 shadow-sm' />
        </span>
      </span>
    </div>
  );
}

/* 8 Instant print: it comes out of the camera's slot pale, and is shaken as it develops */
function InstantPrint({ photo }) {
  return (
    <div className={STAGE}>
      <span className='cl-shake relative grid'>
        <span className='cl-eject-clip grid'>
          <span className={`${PRINT} cl-eject`}>
            <OneShotPicture photo={photo} className={`celebration-develop ${PHOTO}`} />
          </span>
        </span>
        <span className='cl-slot pointer-events-none absolute -bottom-3 left-1/2 h-6 w-[calc(100%+3rem)] -translate-x-1/2 rounded-md border-2 border-atlas-gold-muted bg-atlas-deep shadow-paper' />
      </span>
    </div>
  );
}

/* 9 Glint: the print drops in and develops, a shine runs across it and sparkles catch its corners */
function Glint({ photo }) {
  return (
    <div className={STAGE}>
      <span className={`${PRINT} celebration-print-drop -rotate-2`}>
        <span className='relative grid overflow-hidden'>
          <OneShotPicture photo={photo} className={`celebration-develop ${PHOTO}`} />
          <span className='cl-glint pointer-events-none absolute inset-y-0 -left-1/2 w-1/3 bg-linear-to-r from-transparent via-photo-white/70 to-transparent' />
        </span>
        {[
          { at: '-right-4 -top-4 size-9', delay: '1.05s' },
          { at: '-bottom-3 -left-3 size-7', delay: '1.2s' },
          { at: '-left-5 top-6 size-4', delay: '1.3s' },
        ].map((sparkle) => (
          <svg key={sparkle.at} viewBox='0 0 24 24' className={`cl-sparkle pointer-events-none absolute ${sparkle.at} fill-poster-gold-light drop-shadow`} style={{ '--sparkle-delay': sparkle.delay }}>
            <path d={SPARKLE} />
          </svg>
        ))}
      </span>
    </div>
  );
}

const LOOKS = { viewfinder: Viewfinder, taped: TapedIn, instant: InstantPrint, glint: Glint };

/**
 * Dev only (the celebration lab, 25 Dec 2026, the user's wish for the One Shot's opening: "the
 * circles that expand are terrible and dont really make sense. try some new versions on the dev
 * page"): the One Shot's picture opening its `look` way (celebrationLabOptions.js ONE_SHOT_LAB_TRIES),
 * with no rings or round flash. No tests (the user's rule for the labs).
 */
function LabOneShotPicture({ look, photo }) {
  const Look = LOOKS[look] || Viewfinder;
  return <Look photo={photo} />;
}

export default LabOneShotPicture;
