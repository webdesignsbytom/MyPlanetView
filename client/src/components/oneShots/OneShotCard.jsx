import React from 'react';
import { FaCheck } from 'react-icons/fa';
// Components
import OneShotPicture from './OneShotPicture';
// Utils
import { seenWords } from '@/utils/oneShots/oneShotWords';

/**
 * One item of Life's One Shots in its chapter (OneShotsPanel): its photo as a print in the
 * landmark cards' white frame, straight, never tilted (19 Dec 2026, the user's wish; a thin cream
 * frame before) (the map's own photo of it once its tick has one, else the Commons photo), its
 * name, and for one ticked the year and place in gold under it ("2016, Kenya") and a burgundy seal
 * with a gold tick on the photo's corner (17 Dec 2026, the user's redesign: the photos straight and
 * in full colour, nothing under one not ticked yet). Pressing it opens the item (OneShotDialog);
 * its name says whether it's ticked.
 */
function OneShotCard({ item, photo, tick, onOpen }) {
  const ticked = Boolean(tick);
  // Only the year under the photo (9 Dec 2026, the user's wish): the dialog has the whole date
  const when = ticked ? seenWords(tick, { yearOnly: true }) : '';
  const line = ticked ? seenWords(tick, { short: true }) : '';
  return (
    <li className='grid' data-one-shot={item.key} data-ticked={ticked ? '' : undefined}>
      <button
        type='button'
        onClick={() => onOpen(item.key)}
        // No hover look (17 Dec 2026, the user's wish: the shaded box and gold edge it had went)
        className='grid cursor-pointer content-start gap-1 rounded-md p-1 text-left'
        aria-label={`${item.name}: ${ticked ? `ticked${when ? `, ${when}` : ''}` : 'not yet'}`}
      >
        <span className='relative block'>
          <OneShotPicture
            photo={photo}
            ownUrl={tick?.photo?.thumbUrl || null}
            className='aspect-[4/3] w-full border-4 border-photo-white shadow-paper'
          />
          {ticked ? (
            <span
              aria-hidden='true'
              // The "Tick it" button's burgundy, gold edge and rings as a small seal, its tick gold
              // (atlas-seal; 9 Dec 2026, the user's reports: cream on pale gold, then a gold disc)
              data-one-shot-seal
              className='atlas-seal absolute -right-1.5 -top-1.5 grid h-7 w-7 place-items-center text-xs'
            >
              <FaCheck />
            </span>
          ) : null}
        </span>
        <span className='text-sm font-medium leading-snug text-atlas-cream nophone:text-base'>{item.name}</span>
        {line ? (
          <span className='text-xs font-semibold leading-snug text-atlas-gold nophone:text-sm' data-one-shot-seen=''>
            {line}
          </span>
        ) : null}
      </button>
    </li>
  );
}

export default OneShotCard;
