import React from 'react';
import { FaClipboardCheck } from 'react-icons/fa';
// Styles: the celebrations' animations
import '@/styles/celebration.css';
// Components
import CelebrationOutline from './CelebrationOutline';
import LandmarkModelImage from './LandmarkModelImage';

// Each part pops up in turn before the tick is drawn over them (24 Dec 2026: the outline, the
// photo, the model; styles/celebration.css)
const POP_FIRST = 'celebration-pop-late [--pop-delay:0.2s]';
const POP_PHOTO = 'celebration-pop-late [--pop-delay:0.4s]';
const POP_MODEL = 'celebration-pop-late [--pop-delay:0.6s]';
// A photo on the dimmed page: a print in a white frame (19 Dec 2026, the user's wish). Alone, as
// big as a One Shot's; beside the outline, a little under half the box
const PRINT_ALONE = `grid w-60 max-w-full bg-photo-white p-2 shadow-paper shortphone:w-52 lg:nophone:w-72 ${POP_FIRST}`;
const PRINT_BESIDE = `col-start-1 row-start-1 grid w-[46%] max-w-60 self-center justify-self-end rotate-3 bg-photo-white p-1.5 shadow-paper ${POP_PHOTO}`;
// Where the outline and the model stand: the whole box, or its left part with a photo beside it
const LEFT = 'w-[62%] justify-self-start';

/**
 * A bucket list tick's picture on the celebration screen (21 Dec 2026, the user's wish: "we only
 * need relevant images or models or outlines"; it was the country's three tallest models, which
 * had nothing to do with the thing ticked off). Only what belongs to the tick, in any
 * combination:
 *   - `code`: the outline of the country it was done in (CelebrationOutline), always there when
 *     the tick has one (the user's choice: "outline always");
 *   - `model`: its landmark's little 3D model, when one has been made, standing in front of the
 *     outline's foot;
 *   - `photoUrl`: the photo uploaded with it, as a print beside them.
 * None of them: the bucket list's own mark. `data-bucket-picture` lists the parts shown, for the
 * tests. The parts pop up in turn, then the celebration draws its tick over them (CelebrationTick;
 * 24 Dec 2026). Decorative: the screen names it.
 */
function BucketCelebrationPicture({ code, name, model = null, photoUrl = null }) {
  const parts = [code && 'outline', model && 'model', photoUrl && 'photo'].filter(Boolean);
  if (!parts.length) {
    return (
      <div className='relative grid h-full place-items-center' data-bucket-picture=''>
        <span className={`grid size-32 place-items-center rounded-full border-4 border-double border-poster-cream bg-poster-red-strong text-poster-cream shadow-paper ${POP_FIRST}`}>
          <FaClipboardCheck className='size-14' />
        </span>
      </div>
    );
  }
  // The photo alone (a tick with no country): the big print, as a One Shot's
  if (parts.length === 1 && photoUrl) {
    return (
      <div className='relative grid h-full place-items-center' data-bucket-picture='photo'>
        <span className={`${PRINT_ALONE} rotate-2`} data-celebration-print=''>
          <img src={photoUrl} alt='' className='block aspect-[4/3] w-full object-cover' referrerPolicy='no-referrer' />
        </span>
      </div>
    );
  }
  const place = photoUrl ? LEFT : 'w-full';
  return (
    // One cell, the parts laid over each other in it: the outline, then the print, then the model
    // in front. Wider on a wide screen when a photo shares it
    <div
      className={`relative grid h-full w-full grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] ${photoUrl ? 'lg:nophone:max-w-[27rem]' : 'lg:nophone:max-w-80'}`}
      data-bucket-picture={parts.join(' ')}
    >
      {code ? (
        // Shorter at its foot when a model stands there, so the model covers only its lower part
        <div className={`col-start-1 row-start-1 grid h-full min-h-0 grid-rows-[minmax(0,1fr)] ${place} ${model ? 'pb-[22%]' : ''} ${POP_FIRST}`}>
          <CelebrationOutline code={code} name={name} still />
        </div>
      ) : null}
      {photoUrl ? (
        <span className={PRINT_BESIDE} data-celebration-print=''>
          <img src={photoUrl} alt='' className='block aspect-[4/3] w-full object-cover' referrerPolicy='no-referrer' />
        </span>
      ) : null}
      {model ? (
        <div className={`col-start-1 row-start-1 grid h-full min-h-0 items-end justify-items-center ${place}`}>
          {/* Half the box tall (most of it with no outline behind), never wider than its part */}
          <LandmarkModelImage
            model={model}
            height={8}
            className={`${code ? 'h-1/2!' : 'h-4/5!'} max-w-full! object-contain ${POP_MODEL}`}
          />
        </div>
      ) : null}
    </div>
  );
}

export default BucketCelebrationPicture;
