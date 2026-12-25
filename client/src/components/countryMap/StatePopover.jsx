import React, { useEffect, useId, useLayoutEffect, useRef } from 'react';
// Icons
import { FaCheck } from 'react-icons/fa';
// Components
import CloseStamp from '@/components/common/CloseStamp';
// Utils
import { VISIT_STATUSES, VISIT_STATUS_LABELS } from '@/utils/map/visitStatus';
import { clamp } from '@/utils/functions/numbers';

const MARGIN = 8;
const CHOICES = [...VISIT_STATUSES, { value: null, label: 'Not yet' }];

/**
 * A state pressed on a country's own map (CountryMapView): a luggage-tag card beside the
 * press with its name, level with its close stamp (the card a little wider when a word of the
 * name needs it, never cut mid-word), and how the map stands with it. Editors
 * (`canEdit`) mark it with one of four stamps (the pressed one is the current status);
 * `onChange(status)`, null clears. Then the landmarks in it, if it has any (`landmarks`:
 * `{ id, name, been }`, been to by a passport stamp or a "been here" tick; 15 Dec 2026, the
 * user's wish). Kept on the screen; Escape (CountryMapView) or its close stamp shuts it, and
 * focus goes to its first stamp when it opens.
 */
function StatePopover({ name, status, x, y, canEdit, landmarks = [], onChange, onClose }) {
  const boxRef = useRef(null);
  const landmarksId = useId();

  // Beside the press, never off the screen (its landmarks make it taller)
  useLayoutEffect(() => {
    const box = boxRef.current;
    if (!box) return;
    const left = clamp(x + 12, MARGIN, window.innerWidth - box.offsetWidth - MARGIN);
    const top = clamp(y + 12, MARGIN, window.innerHeight - box.offsetHeight - MARGIN);
    box.style.left = `${left}px`;
    box.style.top = `${top}px`;
  }, [x, y, name, landmarks.length]);

  useEffect(() => {
    boxRef.current?.querySelector('button[aria-pressed]')?.focus({ preventScroll: true });
  }, [name]);

  return (
    <div
      ref={boxRef}
      role='dialog'
      aria-label={name}
      data-state-popover=''
      // 16rem, wider when a word of its name needs it (Höfuðborgarsvæði), never past the screen
      className='ticket-edge paper-aged fixed z-30 grid w-min min-w-64 max-w-[calc(100vw-1rem)] gap-3 rounded-xl p-3 text-poster-ink'
    >
      {/* The name's column at least its longest word, so the card grows to fit it (15 Dec 2026, the
          user's wish: Höfuðborgarsvæði was cut mid-word) */}
      <div className='grid grid-cols-[1fr_auto] items-center gap-2' data-state-popover-title>
        <p className='break-words font-travel text-lg uppercase leading-tight tracking-wide text-colour6'>{name}</p>
        <CloseStamp label={`Close ${name}`} onClick={onClose} />
      </div>
      {canEdit ? (
        <div className='grid grid-cols-2 gap-2' role='group' aria-label={`Been to ${name}?`}>
          {CHOICES.map((choice) => {
            const on = (status ?? null) === choice.value;
            return (
              <button
                key={choice.label}
                type='button'
                aria-pressed={on}
                onClick={() => {
                  if (!on) onChange(choice.value);
                  onClose();
                }}
                className={`${on ? 'btn-poster' : 'btn-paper'} justify-center text-center [--btn-pad-x:0.5rem] [--btn-pad-y:0.25rem] [--btn-size:0.875rem]`}
              >
                {choice.label}
              </button>
            );
          })}
        </div>
      ) : (
        <p className='text-sm font-medium'>{status ? VISIT_STATUS_LABELS[status] : 'Not been yet'}</p>
      )}
      {landmarks.length ? (
        <div className='grid gap-1.5 border-t border-dashed border-poster-brown/50 pt-2.5' data-state-landmarks>
          <p id={landmarksId} className='font-travel text-sm uppercase tracking-wide text-colour9'>
            {landmarks.length === 1 ? 'Landmark' : `Landmarks (${landmarks.length})`}
          </p>
          {/* A long list scrolls inside the card, which stays on the screen */}
          <ul aria-labelledby={landmarksId} className='grid max-h-44 gap-1 overflow-y-auto text-sm'>
            {landmarks.map((landmark) => (
              <li key={landmark.id} data-state-landmark={landmark.id} data-been={landmark.been ? 'true' : undefined} className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-2'>
                <span className='break-words'>{landmark.name}</span>
                {landmark.been ? (
                  <span className='pt-0.5 text-colour6' title='Been here'>
                    <FaCheck aria-hidden='true' />
                    <span className='sr-only'>Been here</span>
                  </span>
                ) : null}
              </li>
            ))}
          </ul>
        </div>
      ) : null}
    </div>
  );
}

export default StatePopover;
