import { Router } from 'express';
import {
  acceptTripOfferHandler,
  declineTripOfferHandler,
  getMyTripOffersHandler,
  getTripOfferHandler,
} from '../controllers/tripOffers.js';
import { attachUserIfPresent, validateAuthentication } from '../middleware/auth.js';
import { createDbRateLimiter } from '../middleware/dbRateLimit.js';
import { SHARE_LOOKUP_RATE_LIMIT } from '../utils/constants/rateLimitConstants.js';

// Mounted at /api/trip-offers: a trip sent to someone who was there (docs/API.md "Sending a trip")
const router = Router();
// Same budget as share links and invites: each looks a secret up
const offerLookupLimiter = createDbRateLimiter({ ...SHARE_LOOKUP_RATE_LIMIT, name: 'trip-offer' });

// The trips waiting for your address (before /:key)
router.get('/', validateAuthentication, getMyTripOffersHandler);
router.post('/accept', offerLookupLimiter, validateAuthentication, acceptTripOfferHandler);
router.post('/decline', offerLookupLimiter, validateAuthentication, declineTripOfferHandler);
// The offer's page, signed out too (by its token), or yours by its id
router.get('/:key', offerLookupLimiter, attachUserIfPresent, getTripOfferHandler);

export default router;
