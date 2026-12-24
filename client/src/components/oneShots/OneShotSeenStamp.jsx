import React from 'react';
// Components
import Postmark from '@/components/common/Postmark';

/**
 * A ticked One Shot's gold rubber stamp, pressed over its dialog's photo in place of the seen line
 * (22 Dec 2026, the user's pick from the design lab, "the seen stamp from 3"): the place over its
 * top (`top`), the day under it (`bottom`), the tick's word in its middle (`word`: "Seen", "Done").
 * For the eye only: the hero writes the line out for a screen reader. Tilted on a navy disc so it
 * reads on any photo. `hang`: wider than a phone it hangs off the photo's foot, over the empty end
 * of the photo bar under it; else it sits on the photo's corner. `id` names its word paths, unique
 * on the page.
 */
function OneShotSeenStamp({ id, top = '', bottom = '', word, hang = false }) {
  return (
    <div
      aria-hidden='true'
      className={`absolute right-3 bottom-3 z-[1] grid size-24 -rotate-12 place-items-center rounded-full bg-atlas-panel/90 p-1 shadow-paper ${
        hang ? 'nophone:right-4 nophone:-bottom-12 nophone:size-32' : 'nophone:size-28'
      }`}
      data-one-shot-stamp=''
    >
      <Postmark
        id={id}
        thinRing
        top={top}
        bottom={bottom}
        middle={
          <text x='100' y='108' textAnchor='middle' fill='currentColor' className='font-atlas' fontSize='24' fontWeight='700' letterSpacing='2'>
            {word.toUpperCase()}
          </text>
        }
        className='w-full text-atlas-gold-bright'
      />
    </div>
  );
}

export default OneShotSeenStamp;
