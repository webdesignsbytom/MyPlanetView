import { useEffect, useRef, useState } from 'react';

export const canObserve = () => typeof IntersectionObserver !== 'undefined';

// The nearest ancestor that scrolls (a map panel's body), else null for the page itself
export function scrollParentOf(node) {
  for (let parent = node?.parentElement; parent; parent = parent.parentElement) {
    if (/(auto|scroll|overlay)/.test(getComputedStyle(parent).overflowY)) return parent;
  }
  return null;
}

/**
 * Loads the next page by itself as a list's end comes near (15 Dec 2026, the user's wish: the
 * photo album had a "Show more photos" button). The returned ref goes on a marker after the
 * list; once it's within `margin` of what's on show in the box that scrolls it (a map panel's
 * body, else the page), `onLoad` runs. Only while `enabled` (more to come, nothing loading, no
 * error): each time it turns on again the marker is looked at afresh, so a page too short to
 * fill the box brings the next one at once. Where the browser can't tell (no
 * IntersectionObserver) nothing runs, and the list keeps its button (`canObserve`).
 */
export default function useLoadNearEnd({ enabled, onLoad, margin = '600px' }) {
  const [node, setNode] = useState(null);
  const onLoadRef = useRef(onLoad);
  useEffect(() => {
    onLoadRef.current = onLoad;
  }, [onLoad]);

  useEffect(() => {
    if (!enabled || !node || !canObserve()) return undefined;
    const observer = new IntersectionObserver(
      (entries) => {
        if (!entries.some((entry) => entry.isIntersecting)) return;
        // Once a page: the next turn on (that page arrived) looks again
        observer.disconnect();
        onLoadRef.current?.();
      },
      { root: scrollParentOf(node), rootMargin: margin },
    );
    observer.observe(node);
    return () => observer.disconnect();
  }, [enabled, node, margin]);

  return setNode;
}
