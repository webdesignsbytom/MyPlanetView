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
function CountryStatusControl({ code, countryName, status, onChange, onOpen = null }) {
  const [editing, setEditing] = useState(false);
  const selectRef = useRef(null);
  const label = status ? VISIT_STATUS_LABELS[status] : 'Not yet';

  useEffect(() => {
    if (!editing) return;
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
        onChange={(next) => onChange(code, next)}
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
