import React, { useId } from 'react';
// Components
import { AddButton, Way } from './cardParts';
import { cardNumbers, cardWays } from './cardData';

// A sticker's scalloped edge in a 200 × 200 box: `n` bumps round a ring, each an arc bulging out
// (going round clockwise, an arc swept clockwise bulges away from the middle)
function scallopPath(n = 24, ring = 88, middle = 100) {
  const points = Array.from({ length: n }, (_, i) => {
    const angle = (i / n) * Math.PI * 2;
    return [middle + ring * Math.cos(angle), middle + ring * Math.sin(angle)];
  });
  const bump = (ring * Math.sin(Math.PI / n) * 1.05).toFixed(2);
  const at = ([x, y]) => `${x.toFixed(2)} ${y.toFixed(2)}`;
  return `M ${at(points[0])} ${points.map((_, i) => `A ${bump} ${bump} 0 0 1 ${at(points[(i + 1) % n])}`).join(' ')} Z`;
}
const SCALLOPS = scallopPath();

// Each sticker's paper, its ink and how it was stuck on (fixed colours, never the poster reds an
// atlas page points at its gold)
const STICKERS = {
  items: { paper: 'fill-(--atlas-red-top)', ink: 'fill-atlas-cream', ring: 'stroke-atlas-cream', lay: '-rotate-6' },
  done: { paper: 'fill-atlas-gold', ink: 'fill-atlas-deep', ring: 'stroke-atlas-deep', lay: 'rotate-3 mt-6 sm:mt-0' },
  left: { paper: 'fill-poster-green', ink: 'fill-atlas-cream', ring: 'stroke-atlas-cream', lay: '-rotate-2 col-span-2 w-1/2 justify-self-center -mt-4 sm:col-span-1 sm:mt-0 sm:w-full' },
};
// A way on: a burgundy pill, as the atlas look's buttons
const BURGUNDY =
  'grid grid-flow-col items-center justify-center gap-2.5 rounded-full border border-atlas-gold-muted bg-linear-to-b from-(--atlas-red-top) to-(--atlas-red) px-5 py-3 text-base leading-tight text-atlas-cream shadow-[0_4px_12px_var(--atlas-shadow)] transition-colors hover:border-atlas-gold hover:text-atlas-gold-bright';

// One sticker: its scalloped paper, a dashed ring, its words round the top and the bottom and its
// number in the middle. Drawn only (aria-hidden): its words are said beside it.
function Sticker({ stat }) {
  const id = `sticker${useId().replace(/[^a-zA-Z0-9]/g, '')}`;
  const look = STICKERS[stat.id];
  return (
    <svg viewBox='0 0 200 200' aria-hidden='true' focusable='false' className='block h-auto w-full drop-shadow-[0_6px_5px_var(--atlas-shadow)]'>
      <path d={SCALLOPS} className={look.paper} />
      <circle cx='100' cy='100' r='80' fill='none' strokeWidth='2' strokeDasharray='5 4' className={look.ring} />
      <path id={`${id}-top`} d='M 36 100 A 64 64 0 0 1 164 100' fill='none' />
      <path id={`${id}-bottom`} d='M 26 100 A 74 74 0 0 0 174 100' fill='none' />
      <text className={look.ink} fontSize='15' fontWeight='700' letterSpacing='2.5' textAnchor='middle'>
        <textPath href={`#${id}-top`} startOffset='50%'>
          {stat.lines[0].toUpperCase()}
        </textPath>
      </text>
      <text className={look.ink} fontSize='15' fontWeight='700' letterSpacing='2.5' textAnchor='middle'>
        <textPath href={`#${id}-bottom`} startOffset='50%'>
          {stat.lines[1].toUpperCase()}
        </textPath>
      </text>
      <text className={look.ink} x='100' y='124' fontSize='60' fontWeight='700' textAnchor='middle'>
        {stat.count}
      </text>
      <text className={look.ink} x='46' y='106' fontSize='14' textAnchor='middle'>
        ★
      </text>
      <text className={look.ink} x='154' y='106' fontSize='14' textAnchor='middle'>
        ★
      </text>
    </svg>
  );
}

/**
 * Option 8 of the bucket list page's numbers card (16 Dec 2026, the user's wish: "draw another
 * few designs in the lab"): an old leather suitcase, its handle, straps and stitching, with the
 * three numbers as vintage travel stickers stuck on it, scalloped, in burgundy, gold and green, each
 * number in the middle and its words round it; then "Add an experience" and the ways on as
 * burgundy pills. The same props as TicketsCard.
 */
function SuitcaseCard({ progress, yours, ownMap, mapHref, onAdd = null, onShowList }) {
  const { stats, done } = cardNumbers(progress, yours);
  return (
    <div data-card-option='suitcase' data-bucket-stats='' data-bucket-progress={done} className='grid w-full gap-6 justify-self-center pt-5 lg:w-[calc(100%-4rem)] xl:w-3/4'>
      <div className='relative grid rounded-[1.75rem] border-2 border-(--atlas-ring-dark) bg-linear-to-br from-(--atlas-ring) to-(--atlas-ring-dark) px-4 pb-8 pt-10 shadow-[0_12px_24px_var(--atlas-shadow)] outline-2 outline-offset-[-12px] outline-atlas-gold/40 outline-dashed sm:px-10'>
        {/* The handle, and two straps round the case */}
        <span aria-hidden='true' className='absolute -top-5 left-1/2 h-7 w-28 -translate-x-1/2 rounded-t-2xl border-[6px] border-b-0 border-(--atlas-ring-dark)' />
        <span aria-hidden='true' className='absolute inset-y-0 left-[16%] w-5 border-x border-(--atlas-ring-dark) bg-(--atlas-ring-dark)/45' />
        <span aria-hidden='true' className='absolute inset-y-0 right-[16%] w-5 border-x border-(--atlas-ring-dark) bg-(--atlas-ring-dark)/45' />
        <ul aria-label='The list in numbers' className='relative grid grid-cols-2 gap-3 sm:grid-cols-3 sm:gap-8'>
          {stats.map((stat) => (
            <li key={stat.id} className={`grid ${STICKERS[stat.id].lay}`}>
              <span className='sr-only' data-bucket-stat={stat.id}>
                {stat.count} {stat.lines.join(' ')}
              </span>
              <Sticker stat={stat} />
            </li>
          ))}
        </ul>
      </div>
      <div className='grid gap-3 sm:grid-cols-2 lg:grid-cols-[1.3fr_1fr_1fr_1fr]'>
        <AddButton onAdd={onAdd} />
        {cardWays({ ownMap, yours, mapHref, onShowList }).map((way) => (
          <Way key={way.key} way={way} className={BURGUNDY}>
            <way.Icon className='h-6 w-auto shrink-0 text-atlas-gold' />
            {way.label}
          </Way>
        ))}
      </div>
    </div>
  );
}

export default SuitcaseCard;
