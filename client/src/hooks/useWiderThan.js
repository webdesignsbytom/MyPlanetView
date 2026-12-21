import { useCallback, useState } from 'react';

/**
 * Whether an element is at least `px` wide, watched as it changes: `[ref, wide]`, the ref a
 * callback to put on the element. False until measured, and where the browser has no
 * ResizeObserver (the tests' jsdom). The photo album's list (22 Dec 2026): its columns only
 * where the gallery has room for them, whatever the screen, as a list beside the album's years
 * is narrower than one on its own.
 */
export default function useWiderThan(px) {
  const [wide, setWide] = useState(false);
  const ref = useCallback(
    (element) => {
      if (!element || typeof ResizeObserver === 'undefined') return undefined;
      const watcher = new ResizeObserver(([entry]) => setWide(entry.contentRect.width >= px));
      watcher.observe(element);
      return () => watcher.disconnect();
    },
    [px],
  );
  return [ref, wide];
}
