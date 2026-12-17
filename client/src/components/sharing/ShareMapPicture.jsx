import React, { useMemo } from 'react';
// Utils
import { PICTURE_VIEW_BOX, pictureLand, picturePins } from '@/utils/sharing/sharePicture';

// A map pin with its tip on its spot (MomentSpotPins' shape: 3 units tall), scaled to the picture
const PIN_PATH = 'M0 0C-0.35-0.7-1-1.25-1-2A1 1 0 0 1 1-2C1-1.25 0.35-0.7 0 0Z';
const PIN_SCALE = 26;

/**
 * The share dialog's picture of what's shared (17 Dec 2026, the user's design): the world, the
 * places been to (`codes`) in gold over the rest of the land, and the map's pinned moments
 * (`pins`, its momentSpots) as red pins, a bucket list tick's in gold, as on the map. Decorative,
 * as the dialog names what's shared; `data-lit` says how many places are gold. The pins are the
 * map's own colours (a `poster-look` island, as the map's drawing on an atlas page).
 */
function ShareMapPicture({ codes, pins = null }) {
  // Drawn again only when the places change, not each new array of the same ones
  const key = (codes || []).join(',');
  const land = useMemo(() => pictureLand(key ? key.split(',') : []), [key]);
  const marks = useMemo(() => picturePins(pins), [pins]);
  return (
    <svg
      viewBox={PICTURE_VIEW_BOX}
      preserveAspectRatio='xMidYMid meet'
      aria-hidden='true'
      data-share-picture=''
      data-lit={land.count}
      className='poster-look block h-auto w-full'
    >
      <path d={land.rest} className='fill-atlas-cream/20 stroke-atlas-deep' strokeWidth={0.6} vectorEffect='non-scaling-stroke' />
      <path d={land.lit} className='fill-atlas-gold stroke-atlas-deep' strokeWidth={0.6} vectorEffect='non-scaling-stroke' data-lit-land='' />
      {marks.map((pin) => (
        <g key={pin.id} transform={`translate(${pin.x} ${pin.y}) scale(${PIN_SCALE})`} data-picture-pin=''>
          <path d={PIN_PATH} strokeWidth={1.5} vectorEffect='non-scaling-stroke' className={`${pin.bucket ? 'fill-poster-gold-bright' : 'fill-poster-red'} stroke-poster-ink`} />
          <circle cy={-2} r={0.42} className='fill-poster-cream' />
        </g>
      ))}
    </svg>
  );
}

export default ShareMapPicture;
