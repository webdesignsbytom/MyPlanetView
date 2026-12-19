import { Router } from 'express';
import { listOffersHandler, offerClickHandler, offersSeenHandler } from '../controllers/offers.js';

// Travel offers (docs/API.md, "Travel offers"). No account needed for any: the cards
// show on share links and public country pages too. The admin's routes are under
// /api/users/admin/offers and /api/users/admin/offer-results.

/** Mounted at /api/offers: the live offers, which the client picks cards from, and the cards seen. */
export const offersRouter = Router();
offersRouter.get('/', listOffersHandler);
offersRouter.post('/seen', offersSeenHandler);

/** Mounted at /go: a card's link. It counts the click, then redirects to the partner. */
export const offerClickRouter = Router();
offerClickRouter.get('/:offerId', offerClickHandler);
