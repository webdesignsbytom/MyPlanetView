import React, { useId } from 'react';

// The ring's middle in the drawing's units: its box is -70 to 270 across and 0 to 200 down, so
// the ring is in the middle with room for its cancellation waves either side
export const POSTMARK_MIDDLE = 100;
const MIDDLE = POSTMARK_MIDDLE;
// The outer ring's outside edge (its radius, 94, and half its line, 1.5), and the gap a wave leaves
const RING_EDGE = 95.5;
const WAVE_GAP = 2;
// Four wavy cancellation lines on the ring's right, each starting at the ring's edge where it
// meets it and running off (18 Dec 2026, the user's wish); drawn again mirrored on the left
const WAVES = [78, 92, 106, 120].map((y) => {
  const start = MIDDLE + Math.sqrt(RING_EDGE ** 2 - (y - MIDDLE) ** 2) + WAVE_GAP;
  return `M ${start.toFixed(2)} ${y} q 5.5 -5 11 0 t 11 0 t 11 0 t 11 0 t 11 0 t 11 0`;
});
// The dots between the ring's words, out from the middle: either side, or at the compass's four
// points when the top and the foot each carry two words
const DOT_OUT = 76.5;
const DOTS = {
  sides: [
    [-1, 0],
    [1, 0],
  ],
  compass: [
    [-1, 0],
    [1, 0],
    [0, -1],
    [0, 1],
  ],
};

// Words spread evenly along their arc: one in its middle, two at a quarter and three quarters
const along = (words) => words.map((word, i) => ({ word, at: `${((2 * i + 1) / (2 * words.length)) * 100}%` }));

/**
 * A passport postmark in gold (18 Dec 2026, the user's design for the travel statistics' World
 * coverage; since 21 Dec 2026 the one drawing behind that stamp, the plan's stamp and the daily
 * landmark's record): a double ring, `top`'s words over it with their letters standing out and
 * `bottom`'s under it upright (a word, or a list spread evenly along the arc), dots between them
 * (`dots`: 'sides' or 'compass'), an inner ring with a dashed one inside it, and four wavy lines
 * running off either side from its edge. The ring's words are `wordSize` units tall, `wordSpacing`
 * apart. `children` are drawn inside it, over the inner ring, in the same units (the middle at
 * `POSTMARK_MIDDLE` across and down). The picture is decorative: whoever draws it says what it
 * shows.
 */
function WavyPostmark({ top, bottom, dots = 'sides', wordSize = 13, wordSpacing = 2.2, children }) {
  const uid = useId();
  const arcs = [
    { key: 'top', words: along([].concat(top)), d: `M 30 ${MIDDLE} A 70 70 0 0 1 170 ${MIDDLE}` },
    { key: 'bottom', words: along([].concat(bottom)), d: `M 18 ${MIDDLE} A 82 82 0 0 0 182 ${MIDDLE}` },
  ];
  return (
    <svg viewBox='-70 0 340 200' aria-hidden='true' focusable='false' className='block w-full text-atlas-gold'>
      <defs>
        {/* The words' baselines: over the top, letters standing out; under the foot, upright */}
        {arcs.map((arc) => (
          <path key={arc.key} id={`${uid}-${arc.key}`} d={arc.d} />
        ))}
      </defs>
      <g fill='none' stroke='currentColor'>
        <circle cx={MIDDLE} cy={MIDDLE} r='94' strokeWidth='3' />
        <circle cx={MIDDLE} cy={MIDDLE} r='89' strokeWidth='1' />
        <circle cx={MIDDLE} cy={MIDDLE} r='64' strokeWidth='1.5' />
        <circle cx={MIDDLE} cy={MIDDLE} r='60' strokeWidth='0.75' strokeDasharray='2 2.5' />
        {/* The waves on the right, then the same on the left, turned over the ring's middle */}
        {[null, `translate(${2 * MIDDLE} 0) scale(-1 1)`].map((flip) => (
          <g key={flip || 'right'} transform={flip || undefined} strokeWidth='1.75' strokeLinecap='round' opacity='0.7' data-stamp-waves=''>
            {WAVES.map((d) => (
              <path key={d} d={d} />
            ))}
          </g>
        ))}
      </g>
      <g fill='currentColor' className='font-atlas' fontSize={wordSize} fontWeight='700' letterSpacing={wordSpacing}>
        {arcs.map((arc) =>
          arc.words.map(({ word, at }) => (
            <text key={`${arc.key}-${word}`}>
              <textPath href={`#${uid}-${arc.key}`} startOffset={at} textAnchor='middle'>
                {word}
              </textPath>
            </text>
          )),
        )}
        {DOTS[dots].map(([x, y]) => (
          <circle key={`${x},${y}`} cx={MIDDLE + x * DOT_OUT} cy={MIDDLE + y * DOT_OUT} r='2.6' data-stamp-dot='' />
        ))}
      </g>
      {children}
    </svg>
  );
}

export default WavyPostmark;
