import React from 'react';

/**
 * A round rubber stamp with an icon in it, tilted, in a double red ring: the empty and loading
 * pages' stamp (PanelEmptyState) and the one over a picture still loading (PictureLoading).
 * `busy`: a dashed ring turns round it while something loads (still with reduced motion). It fills
 * the width of its box, so whoever uses it sizes it (the panels' 7rem; a share of a picture's
 * width), the icon keeping its share of the stamp. `large`: the icon fills more of it (the cookie
 * panel's cookie, a drawing that wants to be seen, not a symbol). Decorative: hidden from
 * screen readers.
 */
function IconStamp({ icon, busy = false, large = false }) {
  return (
    <span aria-hidden='true' className='relative grid aspect-square w-full place-items-center'>
      {busy ? (
        <span data-busy-ring='' className='absolute inset-0 rounded-full border-4 border-dashed border-poster-red/60 motion-safe:animate-[spin_5s_linear_infinite]' />
      ) : null}
      <span
        className={`grid size-[86%] -rotate-6 place-items-center rounded-full border-[6px] border-double border-poster-red bg-poster-paper text-poster-red shadow-paper ${large ? '[&>svg]:size-[66%]' : '[&>svg]:size-[38%]'}`}
      >
        {icon}
      </span>
    </span>
  );
}

export default IconStamp;
