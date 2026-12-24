import React from 'react';

/*
 * Rubber stamps printed worn, as a real stamp is (24 Dec 2026, the user's wishes: "making them
 * look a little worn with little bits missing like a real stamp", tried on the stamps page,
 * /dev/stamps, then "apply the stamp changes from the dev page site wide"): as sharp as a clean
 * print, with a few small crisp bits of the ink missing where it didn't take, about 2.5% of it
 * ("far too much done you cant read half of them" at about 16%), never blurred and never
 * pin-holes. Worn: the pages' postmarks (Postmark, all but the thin-ringed ones), the country and
 * city stamps (passportStampArt's drawStamp) and the passport's stamps (EntryStamp, LandmarkStamp,
 * StampOutline). Never a bit missing from a place's name or a date: those words, marked
 * data-stamp-keep, are drawn outside the worn part ("never effect the name of the places or the
 * dates on the stamps"). The gold postmarks and the round rubber stamps are always printed perfect.
 * Each stamp draws its worn part in a <g> with `filter` and data-stamp-wear, the filter in its own
 * <defs>, so it needs nothing else on the page and is the same when pre-rendered.
 */

const round = (n) => +n.toFixed(4);

/**
 * The filter, for a stamp's <defs>: `id`, `seed`, and `scale`, the stamps page's pixels to one of
 * the drawing's units (where the look was chosen), so the bits are the same share of the stamp at
 * any size. The drawing is never moved or softened, only bits of its ink cut away, each with a hard
 * edge (the steep step from the noise to the cut): a few gaps where the ink missed, and within
 * them some smaller nicks.
 */
export function WornFilter({ id, seed, scale = 1 }) {
  return (
    <filter id={id} x='-5%' y='-5%' width='110%' height='110%' colorInterpolationFilters='sRGB'>
      <feTurbulence type='fractalNoise' baseFrequency={round(0.07 * scale)} numOctaves='4' seed={seed} result='gapNoise' />
      <feColorMatrix in='gapNoise' type='matrix' values='0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  40 0 0 0 -9.6' result='gaps' />
      <feTurbulence type='fractalNoise' baseFrequency={round(0.2 * scale)} numOctaves='2' seed={seed + 100} result='nickNoise' />
      <feColorMatrix in='nickNoise' type='matrix' values='0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  40 0 0 0 -8' result='nicks' />
      <feComposite in='gaps' in2='nicks' operator='in' result='wear' />
      <feComposite in='SourceGraphic' in2='wear' operator='in' />
    </filter>
  );
}

/**
 * A stamp's worn part: `children` in a <g> through its WornFilter (`id`, `seed`, `scale`), with the
 * filter beside it. With `worn` false, the children alone.
 */
export function WornPart({ id, seed, scale, worn = true, children }) {
  if (!worn) return children;
  return (
    <>
      <defs>
        <WornFilter id={id} seed={seed} scale={scale} />
      </defs>
      <g filter={`url(#${id})`} data-stamp-wear={seed}>
        {children}
      </g>
    </>
  );
}
