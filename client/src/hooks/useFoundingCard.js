import { useEffect, useState } from 'react';
// Utils
import { foundingOffered } from '@/utils/plans/foundingPlaces';
import { loadFoundingOffer } from '@/utils/plans/houseCards';

/**
 * GET /billing/founding's offer, asked once a visit while `enabled`: `{ founding, settled }`,
 * `founding` the offer while places are left (else null), `settled` once the answer is in (or
 * failed), so a gallery's own card (utils/plans/houseCards.js) waits for it rather than showing
 * Business's card and then swapping it for the founding one.
 */
export function useFoundingAnswer(enabled) {
  const [answer, setAnswer] = useState({ founding: null, settled: false });

  useEffect(() => {
    if (!enabled) return undefined;
    let alive = true;
    loadFoundingOffer().then((offer) => alive && setAnswer({ founding: offer, settled: true }));
    return () => {
      alive = false;
    };
  }, [enabled]);

  return { founding: enabled && foundingOffered(answer.founding) ? answer.founding : null, settled: enabled && answer.settled };
}

/**
 * The founding members' offer for our own card in a gallery's ad slot (utils/plans/houseCards.js),
 * and since 21 Dec 2026 the home page's plans' banner (components/home/HomePlans.jsx):
 * GET /billing/founding's, asked once a visit while `enabled`, or null (off, no places left, or
 * not here yet).
 */
export default function useFoundingCard(enabled) {
  return useFoundingAnswer(enabled).founding;
}
