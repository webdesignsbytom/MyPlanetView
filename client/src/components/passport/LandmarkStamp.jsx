import React, { createElement, useId } from 'react';
// Components
import UnescoMark from './UnescoMark';
// Utils
import { STAMP_GEOMETRY, fitDateLine, fitName } from '@/utils/passport/stampShapes';
import { stampDate, stampLook } from '@/utils/passport/passportBook';
import { stampOwnName } from '@/utils/passport/stampOwnName';
import { OWN_NAME_DOT, lettersJoin, notLatin } from '@/utils/passport/stampScripts';
import { wornSeed } from '@/utils/passport/wornInk';
// The worn print
import { WornPart } from '@/components/common/WornInk';

// The box a stamp is drawn in on the stamps page, in pixels, for its worn print's scale
const WORN_ROOM = { width: 224, height: 144 };

// One of the shape's parts as an SVG element ({ tag, ...attributes })
const part = ({ tag, ...attrs }, extra = {}) => createElement(tag, { ...attrs, ...extra });

/**
 * One landmark's stamp in the passport, drawn in SVG: one of seven shapes, tilted and inked
 * as the landmark's id decides (so it always looks the same), with the landmark's name set
 * on a curve, its photo in the middle and the date it was stamped, with its country's own
 * name after it (`countryCode`: "12 APR 2019 • 日本"; 16 Dec 2026, the user's wish) where that
 * isn't the English one. UNESCO World Heritage Sites carry a small temple. Decorative: the
 * page says the same in words. Printed worn (components/common/WornInk.jsx; 24 Dec 2026, the
 * user's wish; `worn` false prints it clean), but never its photo, nor the name or the date's line,
 * marked data-stamp-keep and drawn outside the worn part (the user's word: "never effect the name
 * of the places or the dates on the stamps").
 */
function LandmarkStamp({ stamp, countryCode = null, worn = true }) {
  const id = useId();
  const { shape, tilt, ink } = stampLook(stamp.landmarkId);
  const g = STAMP_GEOMETRY[shape];
  const name = fitName(stamp.name, g.name);
  const date = stampDate(stamp.stampedOn);
  const line = fitDateLine(date, stampOwnName(countryCode), g.date.length);

  return (
    <svg
      viewBox={`0 0 ${g.width} ${g.height}`}
      aria-hidden='true'
      focusable='false'
      className={`block h-auto w-full overflow-visible ${ink}`}
      style={{ transform: `rotate(${tilt}deg)` }}
    >
      <defs>
        <clipPath id={`${id}-photo`}>
          {part(g.photo)}
        </clipPath>
        <path id={`${id}-name`} d={g.name.d} />
        <path id={`${id}-date`} d={g.date.d} />
      </defs>
      {/* The photo, never worn (it's the traveller's own), under its frame */}
      {stamp.photo?.thumbUrl ? (
        <image
          href={stamp.photo.thumbUrl}
          width={g.width}
          height={g.height}
          preserveAspectRatio='xMidYMid slice'
          clipPath={`url(#${id}-photo)`}
          {...photoBox(g.photo)}
        />
      ) : null}
      <WornPart id={`${id}-worn`} seed={wornSeed(stamp.landmarkId)} scale={Math.min(WORN_ROOM.width / g.width, WORN_ROOM.height / g.height)} worn={worn}>
        <g fill='none' stroke='currentColor' strokeLinejoin='round' className='opacity-90'>
          {part(g.outer, { strokeWidth: 5 })}
          {part(g.inner, { strokeWidth: 1.5 })}
        </g>
        {/* Ticked "been here" with no photo (23 Nov 2026): the frame says so */}
        {!stamp.photo?.thumbUrl && stamp.ticked ? <BeenHere box={photoBox(g.photo)} /> : null}
        {part(g.photo, { fill: 'none', stroke: 'currentColor', strokeWidth: 2 })}
        {stamp.isUnesco ? g.marks.map(([x, y]) => <UnescoMark key={`${x}-${y}`} x={x} y={y} />) : null}
      </WornPart>
      {/* The name and the date, never worn */}
      <g fill='currentColor' className='font-main font-semibold opacity-90' letterSpacing='0.06em'>
        <text fontSize={name.size} data-stamp-keep='place'>
          <textPath href={`#${id}-name`} startOffset='50%' textAnchor='middle'>
            {name.text}
          </textPath>
        </text>
        {line ? (
          <text fontSize={line.size} data-stamp-keep='date'>
            <textPath href={`#${id}-date`} startOffset='50%' textAnchor='middle'>
              {date}
              {date && line.own ? OWN_NAME_DOT : null}
              {line.own ? (
                <tspan
                  lang={line.own.lang}
                  fontSize={`${line.ownScale}em`}
                  letterSpacing={lettersJoin(line.own.name) ? 0 : undefined}
                  fontWeight={notLatin(line.own.name) ? 'bold' : undefined}
                  data-own-name=''
                >
                  {line.own.name}
                </tspan>
              ) : null}
            </textPath>
          </text>
        ) : null}
      </g>
    </svg>
  );
}

// "Been here" in the photo's frame, for a landmark ticked with no photo: two lines in the ink
function BeenHere({ box }) {
  const x = box.x + box.width / 2;
  const y = box.y + box.height / 2;
  return (
    <g fill='currentColor' className='font-main font-bold opacity-90' fontSize={13} letterSpacing='0.12em' textAnchor='middle' data-stamp-been-here=''>
      <text x={x} y={y - 2}>
        BEEN
      </text>
      <text x={x} y={y + 13}>
        HERE
      </text>
    </g>
  );
}

// The photo's picture fills the box round its frame (the clip cuts it to the frame's shape)
function photoBox(frame) {
  if (frame.tag === 'rect') return { x: frame.x, y: frame.y, width: frame.width, height: frame.height };
  if (frame.tag === 'polygon') {
    const pairs = frame.points.split(' ').map((pair) => pair.split(',').map(Number));
    const xs = pairs.map(([x]) => x);
    const ys = pairs.map(([, y]) => y);
    const x = Math.min(...xs);
    const y = Math.min(...ys);
    return { x, y, width: Math.max(...xs) - x, height: Math.max(...ys) - y };
  }
  const rx = frame.rx ?? frame.r;
  const ry = frame.ry ?? frame.r;
  return { x: frame.cx - rx, y: frame.cy - ry, width: rx * 2, height: ry * 2 };
}

export default LandmarkStamp;
