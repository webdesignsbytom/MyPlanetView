import React from 'react';
// Icons
import { FaPlane } from 'react-icons/fa';
// Components
import { AddButton, Way } from './cardParts';
import { cardNumbers, cardWays } from './cardData';

// The route, a curve over the map from Someday to Done (a quadratic Bézier in a 600 × 230 box)
const FROM = [70, 180];
const BEND = [300, 10];
const TO = [530, 180];
// The globe's grid behind it: lines of latitude, and meridians bowing out from the middle
const LATITUDES = [45, 90, 135, 180];
const MERIDIANS = [90, 170, 250, 350, 430, 510];
// A way on: a gold-edged outline pill, as the compass dial's
const OUTLINE =
  'grid grid-flow-col items-center justify-center gap-2.5 rounded-full border border-atlas-gold-muted px-4 py-2.5 text-base leading-tight text-atlas-cream transition-colors hover:border-atlas-gold hover:text-atlas-gold-bright';

const lerp = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
const xy = ([x, y]) => `${x.toFixed(2)} ${y.toFixed(2)}`;

/** Where the plane is `share` of the way along: the flown part's control point, the point and the way it faces. */
function along(share) {
  const near = lerp(FROM, BEND, share);
  const far = lerp(BEND, TO, share);
  return { bend: near, at: lerp(near, far, share), facing: (Math.atan2(far[1] - near[1], far[0] - near[0]) * 180) / Math.PI };
}

/**
 * Option 14 of the bucket list page's numbers card (16 Dec 2026, the user's wish: "i like the
 * first 4 best. can we make some more in that sort of style"): an in-flight map, the route
 * curving over a globe's grid from Someday to Done, flown in gold as far as the list is ticked
 * off with the plane there (a progressbar), then the three numbers as the screen's readouts and
 * "Add an experience" and the ways on as outline pills. The same props as TicketsCard.
 */
function FlightMapCard({ progress, yours, ownMap, mapHref, onAdd = null, onShowList }) {
  const { stats, items, done, share, percent } = cardNumbers(progress, yours);
  const plane = along(share);
  return (
    <div data-card-option='flight-map' data-bucket-stats='' data-bucket-progress={done} className='atlas-card grid w-full gap-6 justify-self-center px-5 py-6 text-atlas-cream sm:px-8 lg:w-[calc(100%-4rem)] xl:w-3/4'>
      <p className='grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3 text-2xs font-bold uppercase tracking-xl text-atlas-gold sm:text-xs'>
        <FaPlane aria-hidden='true' className='size-4' />
        Your flight to Done
        <span className='text-atlas-gold-bright'>{percent}% flown</span>
      </p>
      <div
        role='progressbar'
        aria-label='Ticked off'
        aria-valuemin={0}
        aria-valuemax={items}
        aria-valuenow={done}
        aria-valuetext={`${done} of ${items} ticked off`}
        className='rounded-xl border border-atlas-gold-muted/50 bg-atlas-deep'
      >
        <svg viewBox='0 0 600 230' aria-hidden='true' focusable='false' fill='none' strokeLinecap='round' className='block h-auto w-full'>
          {LATITUDES.map((y) => (
            <path key={y} d={`M 0 ${y} H 600`} strokeWidth='1' strokeDasharray='2 6' className='stroke-atlas-gold/25' />
          ))}
          {MERIDIANS.map((x) => (
            <path key={x} d={`M ${x} 0 Q ${x + (x - 300) * 0.3} 115 ${x} 230`} strokeWidth='1' className='stroke-atlas-gold/15' />
          ))}
          {/* The whole route dashed, the part flown solid gold over it */}
          <path d={`M ${xy(FROM)} Q ${xy(BEND)} ${xy(TO)}`} strokeWidth='2.5' strokeDasharray='6 7' className='stroke-atlas-gold-muted' />
          {share > 0 ? <path d={`M ${xy(FROM)} Q ${xy(plane.bend)} ${xy(plane.at)}`} strokeWidth='3.5' className='stroke-atlas-gold' /> : null}
          <circle cx={FROM[0]} cy={FROM[1]} r='6' className='fill-atlas-gold' />
          <circle cx={TO[0]} cy={TO[1]} r='9' strokeWidth='2.5' className='stroke-atlas-gold' />
          <circle cx={TO[0]} cy={TO[1]} r='3' className='fill-atlas-gold' />
          <g className='fill-atlas-gold-muted' fontSize='15' fontWeight='700' letterSpacing='3' textAnchor='middle'>
            <text x={FROM[0]} y='214'>
              SOMEDAY
            </text>
            <text x={TO[0]} y='214'>
              DONE
            </text>
          </g>
          <g transform={`translate(${xy(plane.at)}) rotate(${plane.facing.toFixed(1)})`} className='text-atlas-gold-bright'>
            <FaPlane x='-15' y='-15' width='30' height='30' />
          </g>
        </svg>
      </div>
      <ul aria-label='The list in numbers' className='grid grid-cols-3 divide-x divide-atlas-gold/30 border-y border-atlas-gold/30'>
        {stats.map((stat) => (
          <li key={stat.id} className='grid content-start px-2 py-3 text-center sm:px-4'>
            <span className='grid gap-1' data-bucket-stat={stat.id}>
              <strong className='text-3xl font-bold leading-none tabular-nums lining-nums text-atlas-title sm:text-4xl'>{stat.count}</strong>{' '}
              <span className='text-xs uppercase leading-snug tracking-wider text-atlas-muted sm:text-sm'>{stat.lines.join(' ')}</span>
            </span>
          </li>
        ))}
      </ul>
      <div className='grid gap-3 sm:grid-cols-2 lg:grid-cols-[1.3fr_1fr_1fr_1fr]'>
        <AddButton onAdd={onAdd} />
        {cardWays({ ownMap, yours, mapHref, onShowList }).map((way) => (
          <Way key={way.key} way={way} className={OUTLINE}>
            <way.Icon className='h-6 w-auto shrink-0 text-atlas-gold' />
            {way.label}
          </Way>
        ))}
      </div>
    </div>
  );
}

export default FlightMapCard;
