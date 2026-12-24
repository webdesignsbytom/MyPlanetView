import React, { useMemo } from 'react';
// Hooks
import useCountryOutline from '@/hooks/useCountryOutline';
// Utils
import { pastelFill, pastelNumberFor } from '@/utils/map/visitStatus';
import { SCRAP_PAD, scrapDrawing } from '@/utils/scrapbook/mapScrap';

/**
 * A scrap torn from a map, stuck on the page: the place's outline in its pastel (the world map's
 * own colour for it) on the sea, and a pin where the landmark stands. Null for a place with no
 * outline (a micro-state's dot, a pole). A small place's outline is its detailed one (17 Dec
 * 2026, the user's report: Bali was a jagged polygon), fetched once the card is `near` the
 * screen (ScrapbookEntry's useNearScreen), the usual one till then. Decorative: the page says where
 * in words.
 */
function MapScrap({ code, latitude, longitude, near = true, className = '', style }) {
  const outline = useCountryOutline(code, { pad: SCRAP_PAD, fetch: near });
  const drawing = useMemo(() => (outline ? scrapDrawing(code, latitude, longitude, outline) : null), [code, latitude, longitude, outline]);
  if (!drawing) return null;
  const { paths, box, pin, size } = drawing;
  return (
    <span aria-hidden='true' className={`scrap-map ${className}`} style={style} data-map-scrap={code} data-outline-detail={outline.detailed ? 'detailed' : 'usual'}>
      <span className='scrap-map-paper'>
        <svg viewBox={box.join(' ')} preserveAspectRatio='xMidYMid meet' className='block h-full w-full' focusable='false'>
          <g className={`scrap-map-land ${pastelFill(pastelNumberFor(code))}`} strokeWidth={size * 0.012} strokeLinejoin='round'>
            {paths.map((d, i) => (
              <path key={i} d={d} />
            ))}
          </g>
          {pin ? (
            <g transform={`translate(${pin.x} ${pin.y}) scale(${size / 100})`} data-map-scrap-pin=''>
              <circle r='11' className='scrap-map-ring' fill='none' strokeWidth='1.6' strokeDasharray='3 3' />
              <path d='M0 0 C-2 -6 -8 -10 -8 -16 A8 8 0 1 1 8 -16 C8 -10 2 -6 0 0 Z' className='scrap-map-pin' strokeWidth='1.4' />
              <circle cy='-16' r='3' className='scrap-map-pin-hole' />
            </g>
          ) : null}
        </svg>
      </span>
    </span>
  );
}

export default MapScrap;
