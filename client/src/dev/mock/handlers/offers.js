// Mock mode only: the public list of travel offers (docs/API.md, "Travel offers"). A card's
// click, GET /go/:offerId, isn't an API call (it's a link the browser follows): mock mode
// catches those clicks in offerClicks.js. The cards seen are counted (POST /api/offers/seen,
// offers.js countOffersSeen). The admin's routes are in offerAdmin.js.
import { fail, ok, raw, route } from '../mockAdapter';
import { countOffersSeen, liveOffersView } from '../offers';

export function registerOfferRoutes() {
  route('GET', '/api/offers', () => ok({ offers: liveOffersView() }));
  route('POST', '/api/offers/seen', ({ body }) => {
    const answer = countOffersSeen(body);
    return answer.status === 204 ? raw('', 204) : fail(answer.status, answer.message);
  });
}
