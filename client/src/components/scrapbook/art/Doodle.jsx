import React, { memo } from 'react';
// Data
import { DOODLES } from './doodleArt';

/**
 * One of the scrapbook page's drawings (doodleArt.js): a pen doodle in the card's ink
 * (`currentColor`, its lines `pen` pixels wide at any size), or a sticker in its own colours
 * (styles/scrapbook.css .art-<tone>). Decorative: hidden from screen readers. `className` sizes
 * and places it.
 */
function Doodle({ name, className = '', pen = 1.8, ...rest }) {
  const art = DOODLES[name];
  if (!art) return null;
  const stroke = { fill: 'none', stroke: 'currentColor', strokeWidth: pen, strokeLinecap: 'round', strokeLinejoin: 'round', vectorEffect: 'non-scaling-stroke' };
  return (
    <svg viewBox={art.box} aria-hidden='true' focusable='false' className={`block overflow-visible ${className}`} data-doodle={name} {...rest}>
      {art.shapes?.map(({ d, tone }, i) => (
        <path key={`s${i}`} d={d} className={`art-${tone}`} />
      ))}
      {art.lines?.map((d, i) => (
        <path key={`l${i}`} d={d} {...stroke} />
      ))}
      {art.dashed?.map((d, i) => (
        <path key={`d${i}`} d={d} {...stroke} strokeDasharray='2 7' />
      ))}
      {art.rings?.map(([cx, cy, r], i) => (
        <circle key={`r${i}`} cx={cx} cy={cy} r={r} {...stroke} />
      ))}
      {art.dots?.map(([cx, cy, r], i) => (
        <circle key={`o${i}`} cx={cx} cy={cy} r={r} fill='currentColor' />
      ))}
      {art.accents?.map(({ d, tone }, i) => (
        <path key={`a${i}`} d={d} className={`art-line art-${tone}`} fill='none' strokeLinecap='round' strokeLinejoin='round' />
      ))}
    </svg>
  );
}

export default memo(Doodle);
