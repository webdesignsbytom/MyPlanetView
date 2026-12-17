import React from 'react';
// Components
import IconStamp from './IconStamp';

/**
 * Over a picture still loading, while it shows blurred and pulsing (AppImage `loadingIcon`): the
 * photo album's loading stamp, a dashed ring turning round a round stamp with `icon`, in the
 * middle, with no passport stamps behind (16 Dec 2026, the user's wish: "an icon and spinner like
 * in the passport and photo versions ... just the spinner with a map icon"). Two fifths of the
 * picture's width, at most 7rem as on the panels. Fills its positioned box; decorative.
 */
function PictureLoading({ icon }) {
  return (
    <span aria-hidden='true' data-picture-loading='' className='pointer-events-none absolute inset-0 grid place-items-center'>
      <span className='grid w-2/5 max-w-28'>
        <IconStamp icon={icon} busy />
      </span>
    </span>
  );
}

export default PictureLoading;
