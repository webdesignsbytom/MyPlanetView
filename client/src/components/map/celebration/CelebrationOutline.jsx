import React from 'react';
// Components
import PosterImage from '@/components/map/PosterImage';
import PosterPlaceholder from '@/components/map/PosterPlaceholder';
// Hooks
import useCountryOutline from '@/hooks/useCountryOutline';
// Utils
import { ANTARCTICA_POLAR } from '@/utils/map/antarcticaPolar';
import { postersFor } from '@/utils/map/posterData';
import { pastelFill, pastelNumberFor } from '@/utils/map/visitStatus';

/**
 * A place's outline on the celebration screen, as the map draws it, in its own colour (a map
 * design's colour for it too: the `g` carries `data-code`, as on the map), filling its box. A
 * small place's outline is its detailed one (17 Dec 2026, the user's report: Bali was a jagged
 * polygon; useCountryOutline), which `celebrate` in MapExperience fetches before the screen
 * opens. A place with no shape (a micro-state's dot, a pole) shows its poster, or the
 * placeholder card. Decorative: the screen names it. A country's celebration
 * (CountryLandingPicture), a place completed's (CountryCelebrationPicture) and a bucket list
 * tick's (BucketCelebrationPicture) draw it. It pops up as it shows, but `still` (the landing
 * picture times it itself); `pale` draws it in the map's plain land colour, as it waits for the
 * plane to land before its own colour spreads over it (24 Dec 2026), marked
 * `data-celebration-outline-pale`; `gold` all in gold, as a place completed fills with gold to the
 * top (CountryCompletePicture), marked `data-celebration-outline-gold` (neither for a place with no
 * shape).
 */
function CelebrationOutline({ code, name, pale = false, gold = false, still = false }) {
  const outline = useCountryOutline(code);
  const [poster] = outline ? [] : postersFor(code);
  const ice = code === 'AQ';
  const pop = still ? '' : 'motion-safe:animate-model-pop';
  // Its mark, for the tests: the pale one waiting and the gold one are marked apart from the one
  // in its colour
  const tone = pale ? 'pale' : gold ? 'gold' : '';
  const mark = { [tone ? `data-celebration-outline-${tone}` : 'data-celebration-outline']: code };
  // The map's own look for a land not yet visited, or gold; else its colour (a map design's too,
  // by its code)
  const ink = (own) => (pale ? 'fill-map-land stroke-map-land-edge' : gold ? 'fill-poster-gold-light stroke-atlas-gold' : own);
  const codeMark = tone ? undefined : code;
  // Antarctica is drawn as seen from above the South Pole (22 Dec 2026, the user's wish: the
  // map's flat strip looked nothing like it)
  if (ice) {
    return (
      <svg
        viewBox={ANTARCTICA_POLAR.viewBox}
        preserveAspectRatio='xMidYMid meet'
        {...mark}
        data-outline-detail='polar'
        className={`h-full w-full min-h-0 overflow-visible ${pop}`}
      >
        <g data-code={codeMark} className={ink('fill-map-ice stroke-map-ice-edge')}>
          {ANTARCTICA_POLAR.paths.map((d, i) => (
            <path key={i} d={d} strokeWidth={1.5} strokeLinejoin='round' vectorEffect='non-scaling-stroke' />
          ))}
        </g>
      </svg>
    );
  }
  return outline ? (
    <svg
      viewBox={outline.viewBox}
      preserveAspectRatio='xMidYMid meet'
      {...mark}
      data-outline-detail={outline.detailed ? 'detailed' : 'usual'}
      className={`h-full w-full min-h-0 overflow-visible ${pop}`}
    >
      <g data-code={codeMark} className={ink(`${pastelFill(pastelNumberFor(code))} stroke-map-land-edge`)}>
        {outline.paths.map((d, i) => (
          <path key={i} d={d} strokeWidth={1.5} strokeLinejoin='round' vectorEffect='non-scaling-stroke' />
        ))}
      </g>
    </svg>
  ) : tone ? null : (
    <div className={`grid h-full min-h-0 -rotate-3 place-items-center ${pop}`} data-celebration-poster={poster ? poster.name : ''}>
      {poster ? (
        <PosterImage poster={poster} alt='' className='h-full w-auto min-w-0 overflow-hidden shadow-paper' />
      ) : (
        <div className='grid aspect-square h-3/4'>
          <PosterPlaceholder countryName={name} />
        </div>
      )}
    </div>
  );
}

export default CelebrationOutline;
