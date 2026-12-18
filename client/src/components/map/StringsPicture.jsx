import React, { useLayoutEffect, useMemo, useRef, useState } from 'react';
// Components
import MapStrings from './MapStrings';
// Utils
import { buildGridLines, REFERENCE_PX_PER_UNIT } from '@/utils/map/projection';
import { PICTURE_PLACES, PICTURE_STRINGS, picturePins, stringsPictureBox, viewBoxOf } from '@/utils/map/stringsPicture';
import { pictureLand } from '@/utils/sharing/sharePicture';

const GRID = buildGridLines(30, { south: false });
// Until the picture is measured (and in a browser that can't), a guess at a panel's column
const GUESS = { width: 440, height: 620 };

/**
 * The Strings panel's picture (19 Dec 2026, the user's design and words: "it just needs to be a
 * good looking image of a few countries joined by strings"): the world in the atlas's navy and
 * cream, a few places down Europe and Africa lit and tied in a chain (PICTURE_STRINGS), framed in
 * the picture's own shape, measured as it changes (a column beside the controls on wide screens,
 * a strip under the title on a phone). The strings are the map's own (MapStrings) in the chosen
 * `kind`'s colours from the map design, so a colour, opacity or twine chosen in the panel shows
 * here at once. Its pins' rims are cream, as the navy would hide the map's. Decorative.
 */
function StringsPicture({ kind }) {
  const frameRef = useRef(null);
  const [size, setSize] = useState(null);
  useLayoutEffect(() => {
    const frame = frameRef.current;
    if (!frame) return undefined;
    const measure = () => {
      const { width, height } = frame.getBoundingClientRect();
      if (width > 0 && height > 0) setSize((was) => (was?.width === width && was?.height === height ? was : { width, height }));
    };
    measure();
    if (typeof ResizeObserver === 'undefined') return undefined;
    const watcher = new ResizeObserver(measure);
    watcher.observe(frame);
    return () => watcher.disconnect();
  }, []);

  const land = useMemo(() => pictureLand(PICTURE_PLACES), []);
  const strings = useMemo(() => PICTURE_STRINGS.map((string) => ({ ...string, kind })), [kind]);
  const shown = size ?? GUESS;
  const box = useMemo(() => stringsPictureBox(picturePins(), shown.width / shown.height), [shown.width, shown.height]);
  // A twine's strands sit a few pixels apart, as on the map at this scale
  const zoom = shown.width / box.width / REFERENCE_PX_PER_UNIT;

  return (
    <div
      ref={frameRef}
      aria-hidden='true'
      data-strings-picture={kind}
      className='relative h-full min-h-0 w-full overflow-hidden bg-linear-to-b from-atlas-deep via-atlas-panel to-atlas-deep'
    >
      <svg
        viewBox={viewBoxOf(box)}
        preserveAspectRatio='xMidYMid meet'
        focusable='false'
        className='absolute inset-0 h-full w-full [--map-edge:var(--atlas-cream)] [&_path]:[vector-effect:non-scaling-stroke] [&_polyline]:[vector-effect:non-scaling-stroke]'
      >
        <g className='fill-none stroke-atlas-cream/10' strokeWidth={0.6}>
          {[...GRID.parallels, ...GRID.meridians].map((line) => (
            <polyline key={`${line.lat ?? 'm'}-${line.lng ?? 'p'}`} points={line.points} strokeDasharray='3 4' />
          ))}
        </g>
        <path d={land.rest} className='fill-atlas-cream/12 stroke-atlas-cream/25' strokeWidth={0.5} data-picture-land='' />
        <path d={land.lit} className='fill-atlas-gold/35 stroke-atlas-gold/70' strokeWidth={0.6} data-picture-lit={land.count} />
        <MapStrings strings={strings} zoom={zoom} picture />
      </svg>
    </div>
  );
}

export default StringsPicture;
