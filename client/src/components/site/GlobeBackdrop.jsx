import React from 'react';
import { graticule } from '@/utils/site/graticule';

const RADIUS = 500;
const GLOBE = graticule(RADIUS, 15);

/**
 * The atlas look's backdrop (3 Dec 2026): a globe's lines of latitude and longitude in faint
 * gold, tilted as the Earth's axis is (23.4°), behind the middle of the page, with its outline
 * a little brighter. Decorative: hidden from screen readers and from the pointer. Its parent
 * is positioned and isolated (SitePage's main), so it sits over the page's green and under
 * everything else.
 */
export default function GlobeBackdrop() {
  return (
    <div data-globe-backdrop='' aria-hidden='true' className='pointer-events-none absolute inset-0 -z-10 grid place-items-center overflow-hidden'>
      <svg viewBox={`${-RADIUS - 4} ${-RADIUS - 4} ${2 * RADIUS + 8} ${2 * RADIUS + 8}`} className='size-[min(135vmin,72rem)] max-w-none text-atlas-gold' fill='none'>
        <g transform='rotate(-23.4)' stroke='currentColor' strokeWidth='1' vectorEffect='non-scaling-stroke'>
          <g opacity='0.13'>
            {GLOBE.meridians.map((d) => (
              <path key={d} d={d} vectorEffect='non-scaling-stroke' />
            ))}
            {GLOBE.parallels.map((d) => (
              <path key={d} d={d} vectorEffect='non-scaling-stroke' />
            ))}
          </g>
          <path d={GLOBE.outline} opacity='0.3' strokeWidth='1.5' vectorEffect='non-scaling-stroke' />
        </g>
      </svg>
    </div>
  );
}
