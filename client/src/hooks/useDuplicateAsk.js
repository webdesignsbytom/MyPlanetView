import { useCallback, useEffect, useRef, useState } from 'react';

/**
 * The uploaders' one question about photos already on the map (2 Jan 2027, the browser test run's
 * finding 33; utils/photos/duplicatePhotos.js). `ask(count, total)` opens it and resolves true for
 * "Add them anyway", false for "Skip them" (or Escape), so the upload carries on either way from
 * where it asked. `asking` is for DuplicatePhotosAsk: `{ count, total, answer }`, or null. Each
 * question is answered once (the confirm box closes after confirming), and one still open when the
 * uploader goes is taken as "Skip them", so nothing waits on it for ever.
 */
export default function useDuplicateAsk() {
  const [asking, setAsking] = useState(null);
  const pending = useRef(null);
  useEffect(() => () => pending.current?.(false), []);

  const ask = useCallback(
    (count, total) =>
      new Promise((resolve) => {
        const answer = (addAnyway) => {
          if (pending.current !== answer) return;
          pending.current = null;
          setAsking(null);
          resolve(Boolean(addAnyway));
        };
        pending.current?.(false);
        pending.current = answer;
        setAsking({ count, total, answer });
      }),
    [],
  );

  return { ask, asking };
}
