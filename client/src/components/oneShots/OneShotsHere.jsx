import React, { useId, useMemo } from 'react';
import { FaBinoculars, FaCheck } from 'react-icons/fa';
// Hooks
import { useOneShotsHere } from '@/hooks/useOneShots';
// Utils
import { ONE_SHOTS_NAME, ONE_SHOT_TICK_WORDS, oneShotsInPlace, seenWords } from '@/utils/oneShots/oneShotWords';

// How many of the place's still-to-see show before "and N more"
const TO_SEE_SHOWN = 6;

/**
 * Life's One Shots in a country's ticket (CountryPanel; 24 Nov 2026): what the map has seen or
 * done there, and what's usually seen there still to see, each opening it in the panel
 * (`open(itemKey)` from the map page's OneShotsContext). Nothing for a place with neither. What's
 * been seen goes two to a row where the ticket has room (15 Dec 2026, the user's wish).
 * `above`: drawn just before it, only when it shows (the ticket's thin gold line, the same day,
 * the user's wish: "a border above Life's One Shots"). `seenOnly`, for someone who can't change
 * the map (a viewer, a share link): what's been seen alone, nothing at all without it (21 Dec
 * 2026, the user's wish: "still to see" is no visitor's).
 */
function OneShotsHere({ code, countryName, above = null, seenOnly = false }) {
  const headingId = useId();
  const { oneShots, open } = useOneShotsHere();
  const { seen, toSee: allToSee } = useMemo(() => oneShotsInPlace(code, oneShots), [code, oneShots]);
  const toSee = seenOnly ? [] : allToSee;
  if (!seen.length && !toSee.length) return null;
  const item = (shot, children) =>
    open ? (
      <button type='button' onClick={() => open(shot.key)} className='text-left underline-offset-2 hover:underline'>
        {children}
      </button>
    ) : (
      children
    );
  return (
    <>
      {above}
      <section className='grid gap-2' aria-labelledby={headingId} data-one-shots-here={code}>
        <h3 id={headingId} className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-2 font-travel text-lg uppercase leading-tight tracking-wide text-colour9'>
          <FaBinoculars aria-hidden='true' className='text-base' />
          <span>{ONE_SHOTS_NAME}</span>
        </h3>
        {/* Two side by side where the ticket has room (15 Dec 2026, the user's wish), one on a phone:
            columns of at least 14rem, never narrower than half the list, so never three; room
            above and below it (py-2, the same day, the user's wish) */}
        {seen.length ? (
          <ul
            className='grid grid-cols-[repeat(auto-fill,minmax(max(14rem,calc(50%_-_0.5rem)),1fr))] gap-x-4 gap-y-1.5 py-2 text-sm'
            aria-label={`Seen or done in ${countryName}`}
            data-one-shots-seen=''
          >
            {seen.map(({ item: shot, tick }) => (
              <li key={shot.key} className='grid grid-cols-[auto_minmax(0,1fr)] items-start gap-2'>
                <FaCheck aria-hidden='true' className='translate-y-1 text-poster-red' />
                <span>
                  {item(shot, <span className='font-semibold'>{shot.name}</span>)}
                  <span className='block text-xs opacity-80'>{`${ONE_SHOT_TICK_WORDS[shot.list]}${seenWords(tick) ? `: ${seenWords(tick)}` : ''}`}</span>
                </span>
              </li>
            ))}
          </ul>
        ) : null}
        {toSee.length ? (
          <p className='text-sm'>
            <span className='font-medium'>Still to see here: </span>
            {toSee.slice(0, TO_SEE_SHOWN).map((shot, index) => (
              <React.Fragment key={shot.key}>
                {index ? ', ' : ''}
                {item(shot, shot.name)}
              </React.Fragment>
            ))}
            {toSee.length > TO_SEE_SHOWN ? ` and ${toSee.length - TO_SEE_SHOWN} more` : ''}.
          </p>
        ) : null}
      </section>
    </>
  );
}

export default OneShotsHere;
