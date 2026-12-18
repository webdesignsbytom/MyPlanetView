import React from 'react';
import { FiMap } from 'react-icons/fi';
// Hooks
import useCountryOutline from '@/hooks/useCountryOutline';

/**
 * A place's outline as a small gold icon (the country map's list, 18 Dec 2026, the user's
 * design: Mali's shape beside its name): the main country alone, as the celebration draws it
 * (countryOutline.js), filled in the atlas's gold. A place with no shape of its own (a
 * micro-state's dot) shows a folded map instead. Decorative: the name is beside it.
 */
function CountryOutlineIcon({ code, className = 'h-12 w-12' }) {
  const outline = useCountryOutline(code);
  if (!outline) return <FiMap aria-hidden='true' className={`text-atlas-gold ${className}`} />;
  return (
    <svg
      viewBox={outline.viewBox}
      preserveAspectRatio='xMidYMid meet'
      aria-hidden='true'
      focusable='false'
      data-list-outline={code}
      className={`fill-atlas-gold ${className}`}
    >
      {outline.paths.map((d, i) => (
        <path key={i} d={d} />
      ))}
    </svg>
  );
}

export default CountryOutlineIcon;
