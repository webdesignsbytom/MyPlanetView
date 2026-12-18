import React, { Children, useLayoutEffect, useMemo, useRef, useState } from 'react';
import { IoChevronBack, IoChevronForward } from 'react-icons/io5';
// Hooks
import { NoteCloseContext } from '@/hooks/useNoteClose';

// The map's notes that come and go (a trip just ended, a moment's day come round, the year's
// recap, the countdown to the next trip), one at a time, with arrows between them (26 Nov
// 2026, the audit: stacked, they covered Alaska, Hawaii and the west coast on a desktop and
// the top third of a phone's map, Europe included). Each note decides for itself whether it
// shows (it may render nothing, arrive once its data does, or be closed): the stack watches
// which do, and shows the first in the order given until the viewer picks another. `hidden`
// puts the whole stack away (a country's own map is open, its header where the notes sit)
// while every note keeps its state and which one the viewer had moved to.
// Closing any note closes them all (16 Dec 2026, the user's wish: closing one showed the next):
// each note's close stamp goes through `useNoteClose`, which runs every note's own close, and
// the stack stays away for the rest of the page's life, so a note arriving later doesn't pop up.
// `className` places it while it shows (MapExperience: first on a phone). While it shows it's
// marked `data-notes-showing`, so what comes after it can step aside (the goal flag on a phone).
function MapTagStack({ children, hidden = false, className = '' }) {
  const boxRef = useRef(null);
  const notes = Children.toArray(children);
  // The slots (each note's key) with a note in them, in order
  const [present, setPresent] = useState([]);
  // The slot the viewer moved to with the arrows (null: the first present)
  const [chosen, setChosen] = useState(null);
  // Every note closed with one close stamp
  const [allClosed, setAllClosed] = useState(false);
  const closers = useRef(new Set());
  const closing = useMemo(
    () => ({
      register: (close) => {
        closers.current.add(close);
        return () => closers.current.delete(close);
      },
      closeAll: () => {
        for (const close of [...closers.current]) close();
        setAllClosed(true);
      },
    }),
    [],
  );

  useLayoutEffect(() => {
    const box = boxRef.current;
    if (!box) return undefined;
    const read = () => {
      const next = [...box.querySelectorAll(':scope > [data-tag-slot]')].filter((slot) => slot.firstElementChild).map((slot) => slot.dataset.tagSlot);
      setPresent((was) => (was.length === next.length && was.every((slot, i) => slot === next[i]) ? was : next));
    };
    read();
    if (typeof MutationObserver !== 'function') return undefined;
    const watcher = new MutationObserver(read);
    watcher.observe(box, { childList: true, subtree: true });
    return () => watcher.disconnect();
  }, [notes.length]);

  const shown = present.includes(chosen) ? chosen : (present[0] ?? null);
  const place = present.indexOf(shown);
  const step = (by) => setChosen(present[(place + by + present.length) % present.length]);
  const showing = present.length > 0 && !hidden && !allClosed;

  return (
    // Hidden while it has none, so it adds no gap to the column. Its gap is the column's
    // (MapExperience's `gap-2`), so the note, the arrows and the goal tag under them are evenly
    // spaced (16 Dec 2026, the user's report: the arrows sat closer to the note above)
    <div
      ref={boxRef}
      className={showing ? `grid justify-items-start gap-2 ${className}` : 'hidden'}
      data-map-tag-stack={present.length}
      data-notes-showing={showing ? '' : undefined}
      data-notes-closed={allClosed ? '' : undefined}
    >
      <NoteCloseContext.Provider value={closing}>
        {notes.map((note) => (
          <div key={note.key} data-tag-slot={note.key} className={note.key === shown ? 'grid justify-items-start' : 'hidden'}>
            {note}
          </div>
        ))}
      </NoteCloseContext.Provider>
      {present.length > 1 ? (
        <div
          role='group'
          aria-label='More notes'
          className='paper-aged pointer-events-auto grid grid-cols-[auto_auto_auto] items-center gap-1 rounded-full border-2 border-poster-brown px-1 py-0.5 text-xs font-semibold text-poster-ink shadow-paper'
          data-tag-stepper=''
        >
          <button
            type='button'
            onClick={() => step(-1)}
            aria-label='Previous note'
            className='grid h-6 w-6 place-items-center rounded-full text-poster-red-deep transition hover:bg-poster-wash active:scale-95'
          >
            <IoChevronBack aria-hidden='true' />
          </button>
          <span aria-live='polite' className='px-1 tabular-nums'>
            {place + 1} of {present.length}
          </span>
          <button
            type='button'
            onClick={() => step(1)}
            aria-label='Next note'
            className='grid h-6 w-6 place-items-center rounded-full text-poster-red-deep transition hover:bg-poster-wash active:scale-95'
          >
            <IoChevronForward aria-hidden='true' />
          </button>
        </div>
      ) : null}
    </div>
  );
}

export default MapTagStack;
