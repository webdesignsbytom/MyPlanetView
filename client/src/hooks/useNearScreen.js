import { useCallback, useRef, useState } from 'react';

const canObserve = () => typeof IntersectionObserver !== 'undefined';

/**
 * Whether an element has come near the screen yet (within `margin` of it), and stays true
 * once it has: `[ref, near]`, `ref` going on the element. For what's worth fetching only when
 * someone scrolls to it (a wonder's photos on the scrapbook page). Where the browser can't tell
 * (no IntersectionObserver), it's near at once. Only in the browser: the pages using it are
 * never pre-rendered.
 */
export default function useNearScreen({ margin = '600px' } = {}) {
  const [near, setNear] = useState(() => !canObserve());
  const observerRef = useRef(null);

  const ref = useCallback(
    (node) => {
      observerRef.current?.disconnect();
      observerRef.current = null;
      if (!node || !canObserve()) return;
      const observer = new IntersectionObserver(
        (entries) => {
          if (!entries.some((entry) => entry.isIntersecting)) return;
          setNear(true);
          observer.disconnect();
        },
        { rootMargin: margin },
      );
      observer.observe(node);
      observerRef.current = observer;
    },
    [margin],
  );

  return [ref, near];
}
