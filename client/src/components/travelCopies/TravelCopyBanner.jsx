import React, { Suspense, lazy, useEffect, useState } from 'react';
import { createPortal } from 'react-dom';
// Utils
import { keptTravelCopies, preloadTravelCopies, waitingForAnswer } from '@/utils/travelCopies/travelCopyCache';
// Components
import LuggageTag from '@/components/map/LuggageTag';

const TravelCopyReviewDialog = lazy(() => import('./TravelCopyReviewDialog'));

/**
 * On a map, for its owner or a co-owner: a luggage tag when someone asks for copies of their
 * travels from it (docs/API.md, "Travel copies"), opening the request to approve or decline.
 * Every request is also in Settings, "Import and download". The map page loads them behind its loading
 * screen and keeps them (utils/travelCopies/travelCopyCache.js; 8 Dec 2026), so the tag is there
 * as the map shows, and the request opens at once.
 */
function TravelCopyBanner({ mapId }) {
  const [waiting, setWaiting] = useState(() => waitingForAnswer(keptTravelCopies(mapId)));
  const [reviewing, setReviewing] = useState(null);

  useEffect(() => {
    let alive = true;
    // The same request as the map page's loading screen (one or the other starts it), or what's kept
    preloadTravelCopies(mapId).then(() => alive && setWaiting(waitingForAnswer(keptTravelCopies(mapId))));
    return () => {
      alive = false;
    };
  }, [mapId]);

  const first = waiting[0];
  return (
    <>
      {first ? (
        <LuggageTag as='section' aria-label='A request to copy travels' className='max-w-[min(24rem,calc(100vw-1.5rem))] text-sm'>
          <span className='grid gap-1'>
            <span className='font-semibold'>
              {first.requestedBy.name || 'Someone'} asks for copies of their travels as {first.traveller.name}.
            </span>
            {waiting.length > 1 ? (
              <span className='text-xs'>
                And {waiting.length - 1} more {waiting.length === 2 ? 'request' : 'requests'}, in Settings, “This map”.
              </span>
            ) : null}
            <button
              type='button'
              onClick={() => setReviewing(first.id)}
              className='justify-self-start text-xs font-semibold text-poster-red-deep underline underline-offset-2'
            >
              Review it
            </button>
          </span>
        </LuggageTag>
      ) : null}
      {reviewing
        ? createPortal(
            <Suspense fallback={null}>
              <TravelCopyReviewDialog
                requestId={reviewing}
                onClose={() => setReviewing(null)}
                // Answered: off the tag
                onChanged={(r) => r.status !== 'PENDING' && setWaiting((list) => list.filter((w) => w.id !== r.id))}
              />
            </Suspense>,
            document.body,
          )
        : null}
    </>
  );
}

export default TravelCopyBanner;
