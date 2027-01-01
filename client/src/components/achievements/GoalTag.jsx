import React, { useState } from 'react';
// Icons
import { FaFlagCheckered, FaSuitcase } from 'react-icons/fa';
// Components
import LuggageTag from '@/components/map/LuggageTag';
import MapRoundButton from '@/components/map/MapRoundButton';
import CloseStamp from '@/components/common/CloseStamp';
import GoalProgressBar from './GoalProgressBar';
// Utils
import { goalFraction, goalName, goalProgressText, nearestGoal } from '@/utils/achievements/goals';
import { yoursOr } from '@/utils/map/mapOwnerWords';

// The tag folded behind its stamp for the rest of the visit (sessionStorage)
export const GOAL_TAG_CLOSED_KEY = 'mpv:goalTagClosed';
const readClosed = () => {
  try {
    return sessionStorage.getItem(GOAL_TAG_CLOSED_KEY) === '1';
  } catch {
    return false;
  }
};
const saveClosed = (closed) => {
  try {
    if (closed) sessionStorage.setItem(GOAL_TAG_CLOSED_KEY, '1');
    else sessionStorage.removeItem(GOAL_TAG_CLOSED_KEY);
  } catch {
    // Storage blocked: it stays closed for now
  }
};

/**
 * Progress on the map, as a luggage tag under its title (docs/FEATURE-PLAN.md, "Personal
 * goals"): the unmet goal nearest done, with how far it has got; with none open, how many
 * badges are earned. Opens the badges and goals panel (`onIntent` fetches its code first).
 * Hidden by the viewer's map setting `showGoalTag`. On phones it isn't over the map unless
 * asked for: with a goal still to complete it's folded behind a flag, a round rubber stamp
 * like the zoom stamps (MapRoundButton, on its own; pressed in while the tag shows),
 * which shows it and hides it again; with none, phones show nothing (the badges stay a tap
 * away in the stats panel). By CSS below md, so the first render is the same on every screen.
 * Its close stamp (22 Dec 2026, the user's wish) folds it behind that stamp on every screen
 * for the rest of the visit (a suitcase when it counts badges); the stamp brings it back.
 * `whose` (utils/map/mapOwnerWords.js): a visitor's goal is the owner's, "Riley’s next goal" (2 Jan
 * 2027, the browser test run's finding 38); null on the map's own people's, "Next goal".
 */
function GoalTag({ goals, badges, whose = null, onOpen, onIntent }) {
  // null: as the screen has it (phones folded, wider screens shown); true: shown; false: closed
  const [shown, setShown] = useState(() => (readClosed() ? false : null));
  if (!goals || !badges) return null;
  const goal = nearestGoal(goals);
  const earned = badges.filter((b) => b.earnedAt).length;
  const owners = whose !== null && whose !== undefined;
  const kicker = goal ? (owners ? `${yoursOr(whose)} next goal` : 'Next goal') : 'Badges';
  // The close stamp's name, in the middle of a sentence: a name keeps its capital
  const kickerLower = goal ? (owners ? `${yoursOr(whose, { lower: true })} next goal` : 'next goal') : 'badges';
  const title = goal ? goalName(goal) : `${earned} of ${badges.length} earned`;
  const detail = goal ? goalProgressText(goal) : null;
  const fraction = goal ? goalFraction(goal) : badges.length ? earned / badges.length : 0;
  const closed = shown === false;
  const show = (next) => {
    saveClosed(next === false);
    setShown(next);
  };
  // The stamp: on phones whenever there's a goal; on wider screens once the tag is closed
  const stampClass = `${closed ? '' : 'nophone:hidden'} ${goal ? '' : 'phone:hidden'}`;
  // Phones: the tag shows only once the flag opens it, and only when there's a goal
  const onPhones = goal && shown === true ? '' : 'phone:hidden';

  return (
    <div className='grid justify-items-start gap-2'>
      {goal || closed ? (
        <div className={`pointer-events-auto grid ${stampClass}`}>
          <MapRoundButton label={kicker} pressed={shown === true} onClick={() => show(shown === true ? false : true)}>
            {goal ? <FaFlagCheckered aria-hidden='true' /> : <FaSuitcase aria-hidden='true' />}
          </MapRoundButton>
        </div>
      ) : null}
      {closed ? null : (
        <LuggageTag className={`max-w-[min(18rem,calc(100vw-1.5rem))] text-sm transition hover:brightness-105 ${onPhones}`} data-goal-tag=''>
          <span className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-2'>
            <button
              type='button'
              onClick={onOpen}
              onPointerEnter={onIntent}
              onFocus={onIntent}
              onPointerDown={onIntent}
              className='grid min-w-0 gap-1 text-left'
              aria-label={`${kicker}: ${title}${detail ? `, ${detail}` : ''}. Open Badges & Goals`}
            >
              <span className='grid grid-cols-reg items-center gap-1.5 font-travel text-xs uppercase tracking-wide text-poster-brown'>
                {goal ? <FaFlagCheckered aria-hidden='true' /> : <FaSuitcase aria-hidden='true' />}
                {/* An owner's long name wraps, never past the tag at 320 px (finding 38) */}
                <span className='min-w-0 [overflow-wrap:anywhere]'>{kicker}</span>
              </span>
              <span className='truncate font-medium'>{title}</span>
              <span className='grid grid-cols-rev items-center gap-2'>
                <GoalProgressBar fraction={fraction} />
                {detail ? <span className='text-xs'>{detail}</span> : null}
              </span>
            </button>
            <CloseStamp small onClick={() => show(false)} label={`Close: ${kickerLower}`} />
          </span>
        </LuggageTag>
      )}
    </div>
  );
}

export default GoalTag;
