import { useEffect, useState } from 'react';
// Utils
import { foundingOffered } from '@/utils/plans/foundingPlaces';
import { loadFoundingOffer } from '@/utils/plans/houseCards';

/**
 * The founding members' offer for our own card in a gallery's ad slot (utils/plans/houseCards.js),
 * and since 21 Dec 2026 the home page's plans' banner (components/home/HomePlans.jsx):
 * GET /billing/founding's, asked once a visit while `enabled`, or null (off, no places left, or
 * not here yet).
 */
export default function useFoundingCard(enabled) {
  const [founding, setFounding] = useState(null);

  useEffect(() => {
    if (!enabled) return undefined;
    let alive = true;
    loadFoundingOffer().then((offer) => alive && setFounding(offer));
    return () => {
      alive = false;
    };
  }, [enabled]);

  return enabled && foundingOffered(founding) ? founding : null;
}
