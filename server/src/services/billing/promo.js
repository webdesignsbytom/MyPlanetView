// Promo codes (docs/API.md, "Promo codes"). The code is checked before better-auth makes
// the account (auth.js beforeHook) and recorded on the new account's profile once it
// exists. Its offer, the follower's first two months free on the paid plan they choose (a
// member's invite code: the first month), is a Stripe trial on the account's first paid
// Checkout (controllers/billing.js): a card is needed (Checkout's own rule; since 25 Dec 2026 no
// verified address, so the plan page straight after sign-up can pay). The webhook records when the
// free days started (subscriptions.js).
import { normalisePromoCode, promoCodeUsable, promoTrialDays } from '../../utils/promoCodes.js';
import { claimPromoCodeInDB, countPromoUses, findProfilePromo, findPromoCodeByCode, giveLifetimePlanInDB } from '../../domain/promoCodes.js';
import { FOR_LIFE_ENDS_AT } from '../../utils/promoCodes.js';
import { runAfterResponse } from '../../utils/background.js';
import { syncExtraMapsPrice } from './extraMapsPrice.js';

/** A code that a new account may sign up with now, or null. */
export async function usablePromoCode(value, now = new Date()) {
  const code = normalisePromoCode(value);
  if (!code) return null;
  const promo = await findPromoCodeByCode(code);
  if (!promo || !promoCodeUsable(promo, { uses: await countPromoUses(promo.id), now })) return null;
  return promo;
}

/**
 * After sign-up: the code goes on the account, claimed under a lock so its limit holds
 * (claimPromoCodeInDB). One of the user's own codes (`freePlan`) gives its plan for life once
 * the address is verified (giveLifetimePlan; 17 Nov 2026, the audit: it was given to
 * unverified accounts), so an account made already verified gets it now.
 */
export async function recordSignUpPromoCode(user, value, now = new Date()) {
  const promo = await usablePromoCode(value, now);
  if (!promo || !user?.id) return;
  const claimed = await claimPromoCodeInDB({
    userId: user.id,
    promoCodeId: promo.id,
    usable: (row, uses) => promoCodeUsable(row, { uses, now }),
  });
  if (claimed?.freePlan && user.emailVerified) await giveLifetimePlan(user.id);
}

/**
 * The plan for life an account's code gives (`freePlan`), once its address is verified (the
 * user update hook in auth.js, and recordSignUpPromoCode): a complimentary membership ending
 * in FOR_LIFE_ENDS_AT, from whoever made the code, named after it. Given once: an account
 * that has it already gets nothing more. -> true when it was given now
 */
export async function giveLifetimePlan(userId) {
  const profile = await findProfilePromo(userId);
  const promo = profile?.promoCode;
  if (!promo?.freePlan) return false;
  const reason = `Promo code ${promo.code}, for life`;
  const given = await giveLifetimePlanInDB({
    promoCodeId: promo.id,
    maxUses: promo.maxUses,
    grant: { userId, plan: promo.freePlan, endsAt: FOR_LIFE_ENDS_AT, reason, grantedById: promo.createdById ?? null },
  });
  // Extra maps they pay for move to the plan's price (docs/API.md "An extra map's price")
  if (given) runAfterResponse(syncExtraMapsPrice(userId));
  return given;
}

/**
 * The account's free days, if it still has them: `{ code, days }` (60 for a creator's code, 30
 * for a member's invite code), else null. `plan` (optional) is the plan about to be bought:
 * extra maps alone (FREE) get none.
 */
export async function promoTrialFor(userId, plan = 'REGULAR') {
  const profile = await findProfilePromo(userId);
  const days = promoTrialDays(profile, plan);
  return days ? { code: profile.promoCode.code, days } : null;
}
