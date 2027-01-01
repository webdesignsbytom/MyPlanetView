import React from 'react';
import { clamp } from '../../utils/functions/numbers.js';

/**
 * The site's progress bar (22 Dec 2026, the user's wish: "i want uniform style and design across
 * the site"): the video maker's rounded bar with its thin edge, filling in the deeper gold, in
 * place of the browser's own progress element, which drew in its own colour (green on Windows) whatever
 * the site asked. `value` of `max` (a percent by default), named by `label` for screen readers.
 * Used by the video maker, Print or download's zips, the Polarsteps import and the photo scan.
 */
function ProgressBar({ value, max = 100, label }) {
  const done = clamp(Number(value) || 0, 0, max);
  const percent = max > 0 ? (done / max) * 100 : 0;
  return (
    <div
      role='progressbar'
      aria-label={label}
      aria-valuemin={0}
      aria-valuemax={max}
      aria-valuenow={done}
      className='h-3 overflow-hidden rounded-full border border-poster-brown bg-field'
      data-progress-bar
    >
      <div className='h-full bg-poster-red-deep' style={{ width: `${percent}%` }} />
    </div>
  );
}

export default ProgressBar;
