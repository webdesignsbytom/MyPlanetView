import React from 'react';
// Icons
import { momentKindIcon } from './momentKindIcons';

// Each kind of moment's mark (utils/moments/momentKinds.js): a small round rubber stamp in
// the poster red, double-ringed and tilted like the toolbar's, with the kind's picture.
// Decorative: the kind is always written beside it
function MomentStamp({ kind, className = 'h-10 w-10 text-lg' }) {
  const Icon = momentKindIcon(kind);
  return (
    <span
      aria-hidden='true'
      className={`grid -rotate-6 place-items-center rounded-full border-4 border-double border-poster-red bg-poster-paper text-poster-red shadow-paper ${className}`}
    >
      <Icon />
    </span>
  );
}

export default MomentStamp;
