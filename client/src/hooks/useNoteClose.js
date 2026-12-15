import { createContext, useContext, useEffect, useLayoutEffect, useRef } from 'react';

// The map's notes stack (MapTagStack) gives its notes this: a close stamp on any of them closes
// them all, each in its own way (16 Dec 2026, the user's wish: closing the recap showed the
// next note, "both should close").
export const NoteCloseContext = createContext(null);

/**
 * A note's close, as its close stamp should call it. `close` is the note's own (it records the
 * closing as that note does, and does nothing while the note shows nothing). In the stack the
 * stamp closes every note there; outside one, only this note.
 */
function useNoteClose(close) {
  const stack = useContext(NoteCloseContext);
  const latest = useRef(close);
  useLayoutEffect(() => {
    latest.current = close;
  });
  useEffect(() => {
    if (!stack) return undefined;
    return stack.register(() => latest.current());
  }, [stack]);
  return stack ? stack.closeAll : close;
}

export default useNoteClose;
