import React, { useEffect, useState } from 'react';
// Components
import LuggageTag from '@/components/map/LuggageTag';
import CloseStamp from '@/components/common/CloseStamp';
import EntryStamp from '@/components/passport/EntryStamp';
// Hooks
import useNoteClose from '@/hooks/useNoteClose';
// Utils
import { isRecapSeason, loadYearRecap, recapHasAnything, recapTagParts, recapYearFor } from '@/utils/recap/recap';

const CLOSED_KEY = 'mpv:recapTagClosed';

// In December and January, on a map someone is on (not a share link): a luggage tag offering
// the year's recap ("Your 2026 in travel is ready"), once the year has something on the map,
// with a passport stamp from the year and its new stamps and photos (recapTagParts).
// Closed, it stays away for the visit (sessionStorage). The date is read in an effect.
function RecapTag({ mapId, onOpen }) {
  const [shown, setShown] = useState(null);
  const year = shown?.year ?? null;

  useEffect(() => {
    const now = new Date();
    if (!isRecapSeason(now)) return undefined;
    try {
      if (sessionStorage.getItem(CLOSED_KEY) === '1') return undefined;
    } catch {
      // Storage blocked: the tag can show
    }
    let alive = true;
    const wanted = recapYearFor(now);
    loadYearRecap(mapId, wanted)
      .then((recap) => alive && recapHasAnything(recap) && setShown({ year: wanted, ...recapTagParts(recap, wanted) }))
      .catch(() => {});
    return () => {
      alive = false;
    };
  }, [mapId]);

  const close = () => {
    if (!year) return;
    try {
      sessionStorage.setItem(CLOSED_KEY, '1');
    } catch {
      // Storage blocked: it closes for now
    }
    setShown(null);
  };
  // In the map's notes, its close stamp closes them all
  const closeNotes = useNoteClose(close);

  if (!year) return null;
  return (
    <LuggageTag as='section' aria-label={`Your ${year} in travel`} className='max-w-[min(22rem,calc(100vw-1.5rem))] text-sm' data-recap-tag>
      <span className={`grid items-center gap-x-3 gap-y-2 ${shown.stamp ? 'grid-cols-[auto_minmax(0,1fr)_auto]' : 'grid-cols-[minmax(0,1fr)_auto]'}`}>
        {shown.stamp ? (
          <span className='grid w-16' data-recap-tag-stamp={shown.stamp.code}>
            <EntryStamp countryCode={shown.stamp.code} status='VISITED' foot={shown.stamp.foot} inkClass='text-atlas-gold' />
          </span>
        ) : null}
        <span className='grid gap-1'>
          <span className='font-semibold'>Your {year} in travel is ready.</span>
          {shown.words ? <span className='text-xs'>{shown.words}</span> : null}
          <button
            type='button'
            onClick={() => onOpen(year)}
            // 24 px tall at least, by padding (audit 2, 22 Dec 2026, D1)
            className='justify-self-start py-1 text-xs font-semibold text-poster-red-deep underline underline-offset-2'
          >
            See your year
          </button>
        </span>
        <span className='self-start'>
          <CloseStamp small onClick={closeNotes} label={`Close: your ${year} in travel`} />
        </span>
      </span>
    </LuggageTag>
  );
}

export default RecapTag;
