import { useEffect, useRef, useState } from 'react';
// Utils
import { SEEN_MS, SEEN_SHARE } from '@/utils/offers/offerSeen';

/**
 * Calls `onSeen` once a card has been at least half on screen, in a page that's showing, for a
 * second (the travel offers' rule, utils/offers/offerSeen.js); once each time it's drawn. Nothing
 * while `enabled` is false, or in a browser without IntersectionObserver. Returns a ref for the
 * card. useOfferSeen counts an offer card's views with it; our own cards in the ad slots report
 * theirs to analytics (HouseCardTile). A new `resetKey` (another offer in the same card) starts
 * the count again.
 */
export default function useSeenOnce(onSeen, enabled = true, resetKey = null) {
  const [node, setNode] = useState(null);
  const onSeenRef = useRef(onSeen);
  useEffect(() => {
    onSeenRef.current = onSeen;
  });

  useEffect(() => {
    if (!node || !enabled || typeof IntersectionObserver === 'undefined') return undefined;
    let inView = false;
    let timer = null;
    let observer = null;

    const stop = () => {
      if (timer) clearTimeout(timer);
      timer = null;
    };
    const finish = () => {
      stop();
      observer?.disconnect();
      document.removeEventListener('visibilitychange', check);
    };
    function check() {
      if (inView && document.visibilityState === 'visible') {
        timer ||= setTimeout(() => {
          finish();
          onSeenRef.current?.();
        }, SEEN_MS);
      } else stop();
    }

    observer = new IntersectionObserver(
      (entries) => {
        const entry = entries[entries.length - 1];
        inView = entry.isIntersecting && entry.intersectionRatio >= SEEN_SHARE;
        check();
      },
      { threshold: [0, SEEN_SHARE] },
    );
    observer.observe(node);
    document.addEventListener('visibilitychange', check);
    return finish;
  }, [node, enabled, resetKey]);

  return setNode;
}
