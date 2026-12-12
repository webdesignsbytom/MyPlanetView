import React, { memo } from 'react';
// Utils
import { badgeRadius } from '@/utils/map/badges';
import { projectToMap } from '@/utils/map/projection';
import { isAntarctic } from '@/utils/map/specialPlaces';

// A map pin, its tip at (0, 0): a red drop with a cream head, a little smaller than a badge
const PIN_PATH = 'M0 0C-0.35-0.7-1-1.25-1-2A1 1 0 0 1 1-2C1-1.25 0.35-0.7 0 0Z';
// A bucket list item done there (10 Dec 2026): the pin in gold, a tick in its head
const TICK_PATH = 'M-0.36-2L-0.1-1.72L0.38-2.3';

/** The same pin in HTML, for the map key; `bucket`, a bucket list item's. */
export function MomentSpotIcon({ className = 'h-5 w-5', bucket = false }) {
  return (
    <svg viewBox='-1.4 -3.3 2.8 3.6' aria-hidden='true' className={`poster-look ${className}`}>
      <path d={PIN_PATH} strokeWidth={0.18} className={`${bucket ? 'fill-poster-gold-bright' : 'fill-poster-red'} stroke-poster-ink`} />
      <circle cy={-2} r={0.42} className='fill-poster-cream' />
      {bucket ? <path d={TICK_PATH} fill='none' strokeWidth={0.16} strokeLinecap='round' strokeLinejoin='round' className='stroke-poster-ink' /> : null}
    </svg>
  );
}

/**
 * The moments pinned to a spot (`spots`, the map's momentSpots: the server sends a viewer
 * only the shared ones), each a red map pin with its tip on the spot, sized by zoom like
 * the badges and redrawn only when the zoom or the pins change. A pin's title is its
 * moment's; pressing one opens its country (`onSelectCountry`, through the viewport's
 * `afterTap`, as the landmark pins). With Antarctica hidden, its pins go too. A bucket list
 * item's tick (`bucketItemId`; 10 Dec 2026, the user's wish: "pins on the map exactly where
 * they achieved something on their bucket list") is a gold pin with a tick in its head.
 */
function MomentSpotPins({ spots, zoom, showAntarctica = true, onSelectCountry, afterTap }) {
  const r = badgeRadius(zoom) * 0.75;
  return (
    <g
      data-moment-spots={spots.length}
      onClick={(e) => {
        const code = e.target.closest?.('[data-spot-country]')?.getAttribute('data-spot-country');
        if (!code || !onSelectCountry) return;
        e.stopPropagation();
        const select = () => onSelectCountry(code);
        if (afterTap) afterTap(select);
        else select();
      }}
    >
      {spots.map((spot) => {
        if (!showAntarctica && isAntarctic(spot.countryCode)) return null;
        const at = projectToMap(spot.latitude, spot.longitude);
        if (!at) return null;
        return (
          <g
            key={spot.id}
            data-moment-spot={spot.id}
            data-spot-country={spot.countryCode}
            transform={`translate(${at.x} ${at.y}) scale(${r})`}
            className={onSelectCountry ? 'cursor-pointer' : undefined}
          >
            <title>{spot.bucketItemId ? `Bucket list: ${spot.title}` : spot.title}</title>
            <path d={PIN_PATH} strokeWidth={1.5} className={`${spot.bucketItemId ? 'fill-poster-gold-bright' : 'fill-poster-red'} stroke-poster-ink`} />
            <circle cy={-2} r={0.42} className='fill-poster-cream' />
            {spot.bucketItemId ? (
              <path d={TICK_PATH} fill='none' strokeWidth={1.4} strokeLinecap='round' strokeLinejoin='round' className='stroke-poster-ink' data-bucket-spot='' />
            ) : null}
          </g>
        );
      })}
    </g>
  );
}

export default memo(MomentSpotPins);
