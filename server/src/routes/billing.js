import { Router } from 'express';
import {
  changePlanHandler,
  checkoutHandler,
  extraMapsHandler,
  getBillingHandler,
  getDealHandler,
  getFoundingHandler,
  getTrialHandler,
  portalHandler,
  setCurrencyHandler,
  startTrialHandler,
} from '../controllers/billing.js';
import { giftCheckoutHandler } from '../controllers/gifts.js';
import { requireVerifiedEmail as verified, validateAuthentication } from '../middleware/auth.js';
import { createDbRateLimiter, keyByUserId } from '../middleware/dbRateLimit.js';
import { BILLING_RATE_LIMIT } from '../utils/constants/rateLimitConstants.js';

// Mounted at /api/billing (docs/API.md, "Plans and billing"). Signed in; every write
// needs a verified email address and calls Stripe, so it's rate limited per user.
// The webhook (POST /api/billing/webhook) is mounted in server.js, before the JSON
// parser, as it needs the raw body.
const router = Router();
const billingLimiter = createDbRateLimiter({ ...BILLING_RATE_LIMIT, keyFor: keyByUserId });

// The founding members' price as the Pricing page shows it (docs/API.md "Founding members'
// price"): for anyone, signed in or not, so it comes before the sign-in check
router.get('/founding', getFoundingHandler);

router.use(validateAuthentication);

router.get('/', getBillingHandler);
// Free trials (docs/API.md "Free trials"): the running one, and starting one (with a card, through Stripe)
router.get('/trial', getTrialHandler);
// A special offer for a free member (JOBS.md job 22): the running one, for the map's note
router.get('/deal', getDealHandler);
// The currency the account sees prices in (docs/API.md "Prices in your currency"): a setting, no
// payment, so no verified email needed
router.put('/currency', setCurrencyHandler);
router.post('/trials', verified, billingLimiter, startTrialHandler);
router.post('/checkout', verified, billingLimiter, checkoutHandler);
router.post('/change-plan', verified, billingLimiter, changePlanHandler);
router.post('/extra-maps', verified, billingLimiter, extraMapsHandler);
router.post('/portal', verified, billingLimiter, portalHandler);
// A year of a plan as a gift (docs/API.md "Gifts"): a one-off payment
router.post('/gift-checkout', verified, billingLimiter, giftCheckoutHandler);

export default router;
