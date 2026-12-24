import React from 'react';
import { FiCheck } from 'react-icons/fi';
// Components
import PlaneArrow from '@/components/common/PlaneArrow';
// Styles
import '@/styles/daily.css';
// Utils
import { ARROW_TURNS } from '@/utils/daily/arrowTurns';

/**
 * A guess's square, drawn as the result's emoji squares are coloured (styles/daily.css): `kind`
 * 'right' (a tick), 'close', 'near' or 'far' (utils/daily/dailyRules.js squareKind), with an
 * arrow the way from the guess to the landmark (`direction`, a compass point; none, no arrow).
 * Hidden from screen readers: whoever draws it says the guess in words. `small` for the key.
 */
function DailyGuessSquare({ kind, direction = null, small = false }) {
  const size = small ? 'size-5 rounded' : 'size-7 rounded-md';
  const icon = small ? 'size-3' : 'size-4';
  return (
    <span aria-hidden='true' className={`daily-square daily-square-${kind} grid shrink-0 place-items-center ${size}`} data-daily-square={kind}>
      {kind === 'right' ? (
        <FiCheck className={icon} strokeWidth={3.5} />
      ) : direction ? (
        <PlaneArrow way='up' className={`${icon} ${ARROW_TURNS[direction]}`} data-daily-square-way={direction} />
      ) : null}
    </span>
  );
}

export default DailyGuessSquare;
