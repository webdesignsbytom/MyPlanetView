// Hooks
import useSeenOnce from '@/hooks/useSeenOnce';
// Utils
import { noteOfferSeen } from '@/utils/offers/offerSeen';

/**
 * Counts a travel offer card as seen (utils/offers/offerSeen.js): once it has been at least
 * half on screen, in a page that's showing, for a second; once for each time it's drawn.
 * Returns a ref for the card. Nothing is counted without `offerId` and `placement` (an
 * admin's preview), or in a browser without IntersectionObserver.
 */
export default function useOfferSeen(offerId, placement) {
  return useSeenOnce(() => noteOfferSeen(offerId, placement), Boolean(offerId && placement), `${offerId}:${placement}`);
}
