import React from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaCheck, FaCamera } from 'react-icons/fa';
// Constants
import { mapPath } from '@/utils/constants/routes';
// Components
import Button from '@/components/common/Button';

/**
 * A list challenge's things to do (docs/history/HISTORY.md job 23): each with whether you've done it and how
 * many in it have, and for one you haven't, "Tick it off" (`onTick(thing)`, a photo as proof).
 * One of Life's One Shots ticks itself when ticked on your map with a photo: its link opens it
 * there. `canTick`: the challenge takes results now and your map counts.
 */
function ChallengeThings({ challenge, canTick, onTick }) {
  const things = challenge.items ?? [];
  const people = challenge.members.length;
  return (
    <ol className='grid gap-2' aria-label='Things to do' data-challenge-things-list=''>
      {things.map((thing) => (
        <li
          key={thing.id}
          className='grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3 rounded-xl border border-atlas-gold-muted px-4 py-3'
          data-challenge-thing-row={thing.doneByYou ? 'done' : 'todo'}
        >
          <span
            aria-hidden='true'
            className={`grid size-7 place-items-center rounded-full border-2 ${thing.doneByYou ? 'border-atlas-gold bg-atlas-gold text-atlas-night' : 'border-atlas-gold-muted'}`}
          >
            {thing.doneByYou ? <FaCheck className='size-3.5' /> : null}
          </span>
          <span className='grid min-w-0'>
            <span className='break-words font-semibold'>
              {thing.title}
              {thing.doneByYou ? <span className='sr-only'> (done)</span> : null}
            </span>
            <span className='text-xs opacity-80'>
              {thing.doneCount ? `${thing.doneCount} of ${people} done` : 'Nobody yet'}
              {thing.oneShotKey ? ' · One of Life’s One Shots' : ''}
            </span>
          </span>
          {thing.doneByYou || !canTick ? null : thing.oneShotKey && challenge.myMap ? (
            <Link
              to={mapPath(challenge.myMap.id)}
              state={{ openPanel: 'oneShots', itemKey: thing.oneShotKey }}
              className='text-sm font-medium underline underline-offset-4'
              data-challenge-thing-one-shot=''
            >
              Tick it on your map
            </Link>
          ) : (
            <Button small quiet onClick={() => onTick(thing)} ariaLabel={`Tick off ${thing.title} with a photo`}>
              <FaCamera aria-hidden='true' />
              <span>Tick it off</span>
            </Button>
          )}
        </li>
      ))}
    </ol>
  );
}

export default ChallengeThings;
