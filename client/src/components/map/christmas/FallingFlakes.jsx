import React from 'react';

/**
 * Snow falling over the Christmas map (3 Dec 2026, the user's wish), in front of the map and
 * behind its furniture: two layers of flakes (index.css data-snowfall: tiles of soft dots that
 * slide down by their own height, so they loop without a seam), the far one smaller and
 * slower. Only a transform moves, which the compositor runs, so a pan costs nothing more. It
 * takes no presses, and none falls with reduced motion. MapExperience draws it while the
 * viewer's animated sea is on, the switch for the map's moving parts.
 */
function FallingFlakes() {
  return (
    <div aria-hidden='true' data-snowfall='' className='pointer-events-none absolute inset-0 overflow-hidden motion-reduce:hidden'>
      <div data-snow-near='' />
      <div data-snow-far='' />
    </div>
  );
}

export default FallingFlakes;
