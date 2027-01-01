import { useEffect, useState } from 'react';
// Utils
import { keptCredits, loadCredits } from '@/utils/credits/loadCredits';

/**
 * The credits pages' data (utils/credits/loadCredits.js): `sections` (null until here), `failed`,
 * and `retry`, which fetches them again. Drawn at once when an earlier credits page has loaded them.
 */
export default function useCredits() {
  const [attempt, setAttempt] = useState(0);
  const [state, setState] = useState(() => ({ sections: keptCredits(), failed: false }));
  useEffect(() => {
    let live = true;
    setState((prev) => (prev.failed ? { sections: null, failed: false } : prev));
    loadCredits().then(
      (sections) => live && setState((prev) => (prev.sections === sections ? prev : { sections, failed: false })),
      () => live && setState({ sections: null, failed: true }),
    );
    return () => {
      live = false;
    };
  }, [attempt]);
  return { ...state, retry: () => setAttempt((n) => n + 1) };
}
