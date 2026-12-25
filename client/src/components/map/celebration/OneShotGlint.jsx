import React from 'react';
// Styles: the celebrations' animations
import '@/styles/celebration.css';
// Components
import OneShotPicture from '@/components/oneShots/OneShotPicture';
// Utils
import { CELEBRATION_TIMING } from '@/utils/map/celebrations';

// Its photo's print: a white frame (19 Dec 2026, the user's wish: it was the atlas look's cream),
// a little tilted
const PRINT = 'celebration-print-drop relative grid w-60 max-w-full -rotate-2 bg-photo-white p-2 shadow-paper shortphone:w-52 lg:nophone:w-72';
const PHOTO = 'celebration-develop block aspect-[4/3] w-full';
// A four-pointed sparkle
const SPARKLE = 'M12 0C13 8 16 11 24 12C16 13 13 16 12 24C11 16 8 13 0 12C8 11 11 8 12 0Z';
// The sparkles at the print's corners, each a moment after the shine starts
const SPARKLES = [
  { at: '-right-4 -top-4 size-9', after: 0.05 },
  { at: '-bottom-3 -left-3 size-7', after: 0.2 },
  { at: '-left-5 top-6 size-4', after: 0.3 },
];

/**
 * A One Shot's picture as it's celebrated (25 Dec 2026, the user's pick from the celebration lab,
 * its 9, "Glint", in place of the camera's flash and the rings: "the circles that expand are
 * terrible and dont really make sense"): its print drops in and its photo develops from white,
 * in its colours, then a shine runs across the photo and gold sparkles catch the print's corners
 * (CELEBRATION_TIMING.oneShot.glint). `photoUrl`, the map's own photo of it, else `photo`, its
 * photo from Commons (OneShotPicture). With reduced motion the print stands developed, with no
 * shine or sparkles (styles/celebration.css). Decorative.
 */
function OneShotGlint({ photoUrl = null, photo = null }) {
  const glint = CELEBRATION_TIMING.oneShot.glint;
  return (
    <div className='relative grid h-full place-items-center' data-celebration-shot=''>
      <span className={PRINT} data-celebration-print=''>
        <span className='relative grid overflow-hidden'>
          {photoUrl ? (
            <img src={photoUrl} alt='' className={`${PHOTO} object-cover`} referrerPolicy='no-referrer' />
          ) : (
            <OneShotPicture photo={photo} className={PHOTO} />
          )}
          <span
            className='celebration-glint pointer-events-none absolute inset-y-0 -left-1/2 w-1/3 bg-linear-to-r from-transparent via-photo-white/70 to-transparent'
            style={{ '--glint-delay': `${glint}s` }}
            data-celebration-glint=''
          />
        </span>
        {SPARKLES.map((sparkle) => (
          <svg
            key={sparkle.at}
            viewBox='0 0 24 24'
            className={`celebration-sparkle pointer-events-none absolute ${sparkle.at} fill-poster-gold-light drop-shadow`}
            style={{ '--sparkle-delay': `${Math.round((glint + sparkle.after) * 100) / 100}s` }}
            data-celebration-sparkle=''
          >
            <path d={SPARKLE} />
          </svg>
        ))}
      </span>
    </div>
  );
}

export default OneShotGlint;
