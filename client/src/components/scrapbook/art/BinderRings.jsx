import React from 'react';

/**
 * The ring binder's holes down a page's left: three punched through the card, each with a paper
 * reinforcement round it, the page's ground showing through (atlas-leather: the cream in light
 * mode, the leather in dark). The metal rings through them were taken out (25 Dec 2026, the
 * user: "the ring binder design takes up space the page needs ... have the metal parts taken out
 * and just leave the holes", "i wanted the rings removed all all screen sizes", and of the
 * holes, "they should be the pagess background colour"). Decorative.
 */
function BinderRings() {
  return (
    <span className='scrap-rings' aria-hidden='true'>
      {[0, 1, 2].map((i) => (
        <span key={i} className='scrap-ring'>
          <span className='scrap-ring-hole atlas-leather' />
        </span>
      ))}
    </span>
  );
}

export default BinderRings;
