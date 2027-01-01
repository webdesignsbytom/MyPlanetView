import { useMemo } from 'react';
// Hooks
import useOffers from '@/hooks/useOffers';
// Utils
import { deskShelves } from '@/utils/offers/offerContext';

/**
 * Whether the Travel Desk has anything for these places: a partner offer for one of them, or a
 * general one (the shelves TravelDeskDialog would show). With no partners yet there are none, so
 * the desk's button and the country guides' "Plan your trip" banner stay hidden (29 Dec 2026, the
 * user's wish: "alot of that stuff needs to be hidden until we actually have real advertisers to
 * use the space"); they appear on their own once offers are imported. False until the list
 * arrives (in an effect, so a pre-rendered page's first render matches the build) and while
 * `enabled` is false.
 */
export default function useTravelDeskShown(countryCodes, { enabled = true } = {}) {
  const { offers } = useOffers({ enabled });
  return useMemo(() => enabled && deskShelves(offers, countryCodes).length > 0, [enabled, offers, countryCodes]);
}
