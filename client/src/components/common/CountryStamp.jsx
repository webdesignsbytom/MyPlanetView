import React from 'react';
// The stamps
import { ARC_PATH, LOADING_STAMPS, drawStamp } from '@/components/common/passportStampArt';

const BY_CODE = new Map(LOADING_STAMPS.map((stamp) => [stamp.code, stamp]));

/**
 * One of the map's loading screen's country stamps (components/common/passportStampArt.jsx
 * LOADING_STAMPS, by its country's `code`), drawn as the loading screen presses it
 * (components/map/PressedStamp.jsx): its own shape and words, turned by `rotate`, in `ink`
 * (cream, deep, green or orange; its loading ink when none is given). In the poster look
 * (`poster-look`), so its inks are the loading screen's on any page and in either mode. The
 * passport page's top puts them on its prints (19 Dec 2026, the user's wish: "country stamps from
 * the loading map page instead of these little ones"). Decorative; `className` places and sizes
 * it, and anything else given (a data-* mark) goes on the drawing. `id` names its words' arc,
 * unique on the page. Nothing for a code with no stamp. `stamp` draws another stamp of the same
 * kind instead, from its data (a country guide's city stamps, utils/countries/cityStamps.js).
 * Printed worn (components/common/WornInk.jsx), its places' names and dates whole; `worn` false
 * prints it clean (the stamps page's clean row).
 */
function CountryStamp({ id, code, stamp: given = null, rotate = 0, ink, worn = true, className = '', ...rest }) {
  const stamp = given || BY_CODE.get(code);
  if (!stamp) return null;
  const arcId = `${id}-arc`;
  return (
    <svg viewBox='-160 -120 320 240' aria-hidden='true' focusable='false' className={`poster-look overflow-visible ${className}`} {...rest}>
      <defs>
        <path id={arcId} d={ARC_PATH} />
      </defs>
      {drawStamp({ ...stamp, x: 0, y: 0, rotate }, arcId, 'opacity-90', ink || stamp.loadingInk || stamp.ink, worn)}
    </svg>
  );
}

export default CountryStamp;
