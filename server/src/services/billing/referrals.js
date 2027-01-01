// Give a month, get a month (docs/API.md "Give a month, get a month"; 21 Nov 2026, the user's
// wish): a member's own code, and their month when a friend who signed up with it first pays.
// Given by the daily job once that first payment is past its 14 days (28 Dec 2026: a friend who
// takes "Cancel and refund" earns nothing; utils/planRefunds.js). A credit goes to Stripe with the
// reward's own idempotency key, so one tried again after a failure is given once.
import { firstNameOf, offersFreeMonth, referralCodeFor } from '../../utils/referrals.js';
import {
  claimReferralRewardInDB,
  createReferralCodeInDB,
  findReferralCode,
  findFriendsDueRewards,
  findReferrerOf,
  findShareLinkOwner,
  findStripeCustomerOf,
  findUnappliedCredits,
  markReferralRewardAppliedInDB,
} from '../../domain/referrals.js';
import { REWARD_LOOK_BACK_DAYS, rewardsDueBefore } from '../../utils/planRefunds.js';
import { DAY_MS } from '../../utils/time.js';
import { findPromoCodeByCode } from '../../domain/promoCodes.js';
import { stripeClient } from './stripe.js';

/** The member's code, made the first time they ask (a fresh one if the random part is taken). */
export async function ensureReferralCode(user) {
  const existing = await findReferralCode(user.id);
  if (existing) return existing;
  for (let attempt = 0; attempt < 5; attempt++) {
    const code = referralCodeFor(user.name);
    if (await findPromoCodeByCode(code)) continue;
    try {
      return await createReferralCodeInDB(user.id, code);
    } catch (err) {
      if (err?.code !== 'P2002') throw err;
      // Made by another request just now, or the code taken meanwhile
      const made = await findReferralCode(user.id);
      if (made) return made;
    }
  }
  throw new Error('Could not make a referral code');
}

/**
 * The invite a share link of `ownerId`'s map or trip carries for someone signed out
 * (docs/API.md "Where sign-ups come from"): the owner's first name, for the card's "Like
 * Charlie's map?", and their own invite code, made the first time it's needed (as "Invite a
 * friend" makes it) while they offer a free month (`offersFreeMonth`) and the code is on, else
 * null. -> `{ from, code }`, or null with no owner.
 */
export async function shareLinkInvite(ownerId) {
  const owner = ownerId ? await findShareLinkOwner(ownerId) : null;
  if (!owner) return null;
  const from = firstNameOf(owner.name);
  if (!offersFreeMonth(owner)) return { from, code: null };
  const code = await ensureReferralCode(owner);
  return { from, code: code?.code && code.active !== false ? code.code : null };
}

/** A CREDIT reward given through Stripe (money off the member's next invoices), once. */
async function applyCredit(reward, now) {
  if (reward.kind !== 'CREDIT' || reward.appliedAt) return;
  const customer = await findStripeCustomerOf(reward.referrerId);
  if (!customer) return;
  const stripe = await stripeClient();
  // Negative: money off the customer's next invoices
  await stripe.customers.createBalanceTransaction(
    customer,
    { amount: -reward.amountPence, currency: reward.currency ?? 'gbp', description: 'A free month: a friend you invited joined' },
    { idempotencyKey: `referral-reward-${reward.id}` },
  );
  await markReferralRewardAppliedInDB(reward.id, now);
}

/**
 * A friend's first payment is past its 14 days: the month for whoever invited them, once.
 * -> the reward, or null when nobody did
 */
export async function rewardReferrerFor(friendId, now = new Date()) {
  const referrerId = await findReferrerOf(friendId);
  if (!referrerId || referrerId === friendId) return null;
  const reward = await claimReferralRewardInDB({ referrerId, friendId, now });
  await applyCredit(reward, now);
  return reward;
}

/**
 * The daily job (controllers/mediaGeneric.js): the month for each friend whose first payment is
 * past its 14 days and wasn't refunded, then credits Stripe didn't take, tried again. One failing
 * never stops the rest; what's left after `budgetMs` waits for the next day. -> `{ count }`, the
 * months given
 */
export async function giveDueReferralRewards({ budgetMs = 15000, now = new Date() } = {}) {
  const deadline = Date.now() + budgetMs;
  const before = rewardsDueBefore(now);
  const since = new Date(before.getTime() - REWARD_LOOK_BACK_DAYS * DAY_MS);
  let count = 0;
  for (const friendId of await findFriendsDueRewards({ before, since })) {
    if (Date.now() > deadline) break;
    try {
      if (await rewardReferrerFor(friendId, now)) count++;
    } catch (err) {
      console.error('[billing] referral reward failed (tried again tomorrow):', err?.message);
    }
  }
  for (const reward of await findUnappliedCredits()) {
    if (Date.now() > deadline) break;
    try {
      await applyCredit(reward, now);
    } catch (err) {
      console.error('[billing] referral credit failed (tried again tomorrow):', err?.message);
    }
  }
  return { count };
}
