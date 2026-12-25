// Mock mode only: one free trial per card (docs/API.md "Free trials"; the server's
// services/billing/trialCards.js). There's no card here: the mock panel's "Card had a free trial"
// stands for a card that had one on another account, so a Checkout's free days are refused as the
// webhook refuses them: no subscription, no plan tried, no promo month used, and the pages say so
// for a day (`trialRefusedAt` on the user, as the server's latest TrialCard row).
import { trialRefusalView } from '@/utils/plans/trials';

/** The panel's switch: the next Checkout's free days are on a card that had a free trial. */
export const cardHadTrial = (user) => user?.mockCardHadTrial === true;

/** A Checkout's free days refused. */
export function refuseTrial(user, now = new Date()) {
  user.trialRefusedAt = now.toISOString();
}

/** Free days that went through are the latest: the notice goes. */
export function trialWentThrough(user) {
  if (user) user.trialRefusedAt = null;
}

/** GET /billing's and GET /billing/trial's `trialRefused`. */
export const trialRefusalOf = (user, { hasSubscription = false, now = new Date() } = {}) =>
  trialRefusalView(user?.trialRefusedAt ? { refusedAt: user.trialRefusedAt } : null, now, { hasSubscription });
