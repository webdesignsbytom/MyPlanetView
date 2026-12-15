import React from 'react';
// Components
import { ExpeditionStampIcon, StarBadgeIcon } from './StarBadge';
import { MomentMarkIcon } from './MomentMark';
import { MomentSpotIcon } from './MomentSpotPins';
import LuggageTag from './LuggageTag';
// Utils
import { PLANNED_OUTLINE } from '@/utils/map/visitStatus';

// What the map's marks mean (shown on wide screens), on a luggage tag. Every country has
// its own colour; the badges and outlines show where you've been, the gold stamp which
// special places (Antarctica and the poles) you've reached, the pinned note where
// there are moments (while `showMoments`, the viewer's setting, is on), the gold pin of
// a landmark stamped in the passport (once the map has one; pins show zoomed in), and a
// planned trip's dash-dot outline (once one goes somewhere not yet visited: `showPlanned`).
// `visitedLook`: how the map's design shows the places been to (25 Nov 2026, the user's wish):
// their badges, a colour (`--map-visited`, the design's) in their place, or both.
// `christmas`: the Christmas map's paper (MapExperience's data-christmas, 3 Dec 2026): 'visited'
// wraps the places visited in red and lived in in green, 'unvisited' the places not been to;
// the paper takes the visited look's place.
// Its words can't be selected (select-none; 16 Dec 2026, the user's wish), as the banner's.
function MapLegend({ showMoments = true, showSpots = false, showBucketSpots = false, showStamps = false, showPlanned = false, visitedLook = 'BADGE', christmas = null }) {
  return (
    <LuggageTag className='select-none text-xs' data-map-key>
      <ul aria-label='Map key' className='grid gap-1'>
        {christmas ? <ChristmasKey wrap={christmas} /> : null}
        {visitedLook !== 'BADGE' && !christmas ? (
          <li className='grid grid-cols-reg items-center gap-2' data-key-visited-colour>
            <span aria-hidden='true' className='h-3 w-5 border border-map-land-edge bg-map-visited' />
            Visited or lived there
          </li>
        ) : null}
        {visitedLook !== 'COLOUR' || christmas ? (
          <>
            <li className='grid grid-cols-reg items-center gap-2'>
              <StarBadgeIcon />
              Visited
            </li>
            <li className='grid grid-cols-reg items-center gap-2'>
              <StarBadgeIcon lived />
              Lived there
            </li>
          </>
        ) : null}
        <li className='grid grid-cols-reg items-center gap-2'>
          <ExpeditionStampIcon />
          Special place
        </li>
        <li className='grid grid-cols-reg items-center gap-2'>
          <span aria-hidden='true' className='h-3 w-5 border-2 border-dashed border-map-wish bg-map-visit-3' />
          Want to go
        </li>
        {showPlanned ? (
          <li className='grid grid-cols-reg items-center gap-2'>
            <svg aria-hidden='true' viewBox='0 0 20 12' className='h-3 w-5'>
              <rect x='1' y='1' width='18' height='10' rx='1.5' className={`fill-map-visit-3 ${PLANNED_OUTLINE}`} />
            </svg>
            Planned trip
          </li>
        ) : null}
        {showMoments ? (
          <li className='grid grid-cols-reg items-center gap-2'>
            <MomentMarkIcon />
            Moments
          </li>
        ) : null}
        {showMoments && showSpots ? (
          <li className='grid grid-cols-reg items-center gap-2'>
            <MomentSpotIcon />
            A moment’s spot
          </li>
        ) : null}
        {showMoments && showBucketSpots ? (
          <li className='grid grid-cols-reg items-center gap-2'>
            <MomentSpotIcon bucket />
            Bucket list, done here
          </li>
        ) : null}
        {showStamps ? (
          <li className='grid grid-cols-reg items-center gap-2'>
            <span aria-hidden='true' className='mx-1 h-3 w-3 rounded-full border-[3px] border-map-land bg-map-stamp outline outline-1 outline-map-edge' />
            Stamped landmark
          </li>
        ) : null}
      </ul>
    </LuggageTag>
  );
}

// The paper's rows: a swatch of it, and what it wraps
function ChristmasKey({ wrap }) {
  const swatch = (green = false) => (
    <span aria-hidden='true' className={`xmas-paper h-3 w-5 border border-map-land-edge ${green ? 'xmas-paper-green' : ''}`} />
  );
  if (wrap === 'unvisited') {
    return (
      <li className='grid grid-cols-reg items-center gap-2' data-key-christmas='unvisited'>
        {swatch()}
        Not been yet
      </li>
    );
  }
  return (
    <>
      <li className='grid grid-cols-reg items-center gap-2' data-key-christmas='visited'>
        {swatch()}
        Wrapped: visited
      </li>
      <li className='grid grid-cols-reg items-center gap-2' data-key-christmas='lived'>
        {swatch(true)}
        Wrapped: lived there
      </li>
    </>
  );
}

export default MapLegend;
