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
  refundPlanHandler,
  setCurrencyHandler,
  startTrialHandler,
  syncBillingHandler,
} from '../controllers/billing.js';
import { giftCheckoutHandler } from '../controllers/gifts.js';
import { requireVerifiedEmail as verified, validateAuthentication } from '../middleware/auth.js';
import { createDbRateLimiter, keyByUserId } from '../middleware/dbRateLimit.js';
import { BILLING_RATE_LIMIT } from '../utils/constants/rateLimitConstants.js';

// Mounted at /api/billing (docs/API.md, "Plans and billing"). Signed in; every write calls
// Stripe, so it's rate limited per user. Paying needs no verified email (25 Dec 2026, the user's
// decision: the plan page straight after sign-up goes on to payment before the email link is
// clicked; 26 Dec 2026, changing plan and extra maps too, as the map page pays for those), and nor
// does Stripe's portal, so whoever paid can always cancel or change their card (a mistyped address
// is never verified). A gift still needs one: it emails someone else.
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
// A special offer for a free member (HISTORY.md job 22): the running one, for the map's note
router.get('/deal', getDealHandler);
// The currency the account sees prices in (docs/API.md "Prices in your currency"): a setting, no
// payment, so no verified email needed
router.put('/currency', setCurrencyHandler);
router.post('/trials', billingLimiter, startTrialHandler);
router.post('/checkout', billingLimiter, checkoutHandler);
router.post('/change-plan', billingLimiter, changePlanHandler);
router.post('/extra-maps', billingLimiter, extraMapsHandler);
router.post('/portal', billingLimiter, portalHandler);
// Back from Checkout: the subscription Stripe has, recorded at once (docs/API.md "Plans and
// billing"); no verified email, as paying needs none
router.post('/sync', billingLimiter, syncBillingHandler);
// "Cancel and refund" (docs/API.md "Refunds"): the first payment back within 14 days, the plan
// ended now; no verified email, as whoever paid can always cancel
router.post('/refund', billingLimiter, refundPlanHandler);
// A year of a plan as a gift (docs/API.md "Gifts"): a one-off payment
router.post('/gift-checkout', verified, billingLimiter, giftCheckoutHandler);

export default router;
