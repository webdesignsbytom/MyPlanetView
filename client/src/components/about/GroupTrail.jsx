import React from 'react';
// Icons
import { LuCompass, LuTentTree } from 'react-icons/lu';

// Each kind of map's trails, dashed as a flight path (viewBox 80 × 36), ending at the drawing on
// their right (78, 18): `own` the trails that start apart, `together` the one they carry on as
// once they've met. One winding on its own; two, then three, meeting and going on together
const TOGETHER = 'M 44 18 C 56 18, 64 14, 78 18';
const TRAILS = {
  solo: { own: ['M 2 30 C 14 36, 18 4, 36 10 S 62 26, 78 18'], together: null },
  couple: { own: ['M 2 6 C 18 4, 30 18, 44 18', 'M 2 30 C 18 32, 30 18, 44 18'], together: TOGETHER },
  family: {
    own: ['M 2 4 C 18 2, 30 18, 44 18', 'M 2 18 C 14 10, 28 24, 44 18', 'M 2 32 C 18 34, 30 18, 44 18'],
    together: TOGETHER,
  },
};

// A map pin with a heart in it, drawn as Lucide's line icons are (24 × 24, a 2 stroke): two
// travellers, one map
function HeartPin({ className = '' }) {
  return (
    <svg viewBox='0 0 24 24' focusable='false' className={className} fill='none' stroke='currentColor' strokeWidth='2' strokeLinecap='round' strokeLinejoin='round'>
      <path d='M20 10c0 4.993-5.539 10.193-7.399 11.799a1 1 0 0 1-1.202 0C9.539 20.193 4 14.993 4 10a8 8 0 0 1 16 0' />
      <path
        d='M12 13.6 9.7 11.3a1.55 1.55 0 0 1 2.3-2.1 1.55 1.55 0 0 1 2.3 2.1Z'
        fill='currentColor'
        strokeWidth='1.2'
      />
    </svg>
  );
}

// What each one's trails lead to, as its photo and its people: the lone traveller with a map,
// the couple's one map, the family out walking
const ENDS = {
  solo: LuCompass,
  couple: HeartPin,
  family: LuTentTree,
};

/**
 * The foot of a "Who it is for" ticket on the About page (AboutGroups; 20 Dec 2026, the user's
 * wish: "something other than barcodes ... something different for each one"): gold dashed trails
 * to a drawing. A solo map's one trail winds to a compass; a couple's two meet and go on together
 * to a map pin with a heart; a family's three meet and go on together to a tent. Decorative: the
 * card's words say who it's for.
 */
export default function GroupTrail({ kind, className = '' }) {
  const trails = TRAILS[kind];
  const End = ENDS[kind];
  if (!trails || !End) return null;
  return (
    <span aria-hidden='true' data-about-group-trail={kind} className={`grid grid-cols-[5rem_auto] items-center text-atlas-gold ${className}`}>
      <svg viewBox='0 0 80 36' focusable='false' className='h-9 w-20' fill='none' stroke='currentColor' strokeWidth='1.5' strokeLinecap='round' strokeDasharray='3 3.5'>
        {trails.own.map((d) => (
          <path key={d} d={d} data-trail='' />
        ))}
        {trails.together ? <path d={trails.together} data-trail-together='' /> : null}
      </svg>
      <End className='size-8' />
    </span>
  );
}
