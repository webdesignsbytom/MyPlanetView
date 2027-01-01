import React, { useEffect, useRef, useState } from 'react';
// Components
import VisitStatusSelect from './VisitStatusSelect';
// Utils
import { VISIT_STATUS_LABELS } from '@/utils/map/visitStatus';
import { visitStampClass } from '@/utils/map/visitStamp';

// A country's status in the country list. 224 dropdowns made the list slow to open, so
// each row shows a button, drawn as a rubber stamp (visitStamp.js), and only the row being changed
// gets the real one: pressing the button (click, tap, Enter or Space) swaps the dropdown
// in, focused and, where the browser allows, already open. Once focus leaves it, it's a
// button again. Screen readers hear "Status for France: Visited, button", then the
// dropdown itself, so every row can still be reached and changed from the keyboard.
// `onOpen(code)` is told as the dropdown opens (MapExperience fetches a small place's detailed
// outline then, for its celebration; 17 Dec 2026).
// A status chosen turns it back into its stamp at once, with focus on it (2 Jan 2027, the browser
// test run's finding 11: after "Lived there" was chosen for Japan the country list had closed,
// where "Where have you been?" left it open). The dropdown stayed swapped in, focused and looking
// still open, for the second or so the save and the celebration took: Escape or a press beside it
// on the dimmed map, to put it away, shut the whole list under the celebration. And as the
// celebration took focus the dropdown went, so "Carry on" had nothing in the list to give focus
// back to; now it's this stamp.
function CountryStatusControl({ code, countryName, status, onChange, onOpen = null }) {
  const [editing, setEditing] = useState(false);
  const selectRef = useRef(null);
  const stampRef = useRef(null);
  // Focus goes back to the stamp when a choice (not focus leaving) swaps the dropdown out
  const refocusRef = useRef(false);
  const label = status ? VISIT_STATUS_LABELS[status] : 'Not yet';

  useEffect(() => {
    if (!editing) {
      if (refocusRef.current) stampRef.current?.focus();
      refocusRef.current = false;
      return;
    }
    const select = selectRef.current;
    select?.focus();
    try {
      // The press still counts as the user's gesture here
      select?.showPicker?.();
    } catch {
      // Not supported (Safari) or not allowed: it's focused, so a second press opens it
    }
  }, [editing]);

  if (editing) {
    return (
      <VisitStatusSelect
        refProp={selectRef}
        id={`status-${code}`}
        countryName={countryName}
        status={status}
        onChange={(next) => {
          refocusRef.current = true;
          setEditing(false);
          onChange(code, next);
        }}
        onBlur={(e) => {
          // Focus moving into the dropdown's own list isn't leaving it
          if (e.relatedTarget && e.currentTarget.contains(e.relatedTarget)) return;
          setEditing(false);
        }}
      />
    );
  }

  return (
    <button
      ref={stampRef}
      type='button'
      onClick={() => {
        onOpen?.(code);
        setEditing(true);
      }}
      aria-haspopup='listbox'
      aria-label={`Status for ${countryName}: ${label}`}
      className={`${visitStampClass(status)} transition hover:rotate-0 hover:shadow-paper focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-colour6`}
    >
      <span className='truncate'>{label}</span>
      <span aria-hidden='true'>▾</span>
    </button>
  );
}

export default CountryStatusControl;
